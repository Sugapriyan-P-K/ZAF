import os
import ssl
import httpx

# Fix SSL issues in corporate environments
# os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = ""
# os.environ["SSL_CERT_FILE"] = ""

import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, AIMessage, ToolMessage, HumanMessage
from langchain_core.tools import tool

from src.state import AgentState
from src.schemas import RouterDecision, JustificationDecision, EvaluatorDecision, ComplianceDecision
from src.prompts import ROUTER_PROMPT, JUSTIFICATION_PROMPT, SOFTWARE_EVAL_PROMPT, HARDWARE_EVAL_PROMPT, COMPLIANCE_PROMPT
from src.mock_db import COMPANY_CATALOG

@tool
def serper_search(query: str) -> str:
    """Search Google via Serper API for recent results and information. Use this to look up hardware specs, software alternatives, or verify claims."""
    try:
        from langchain_community.utilities import GoogleSerperAPIWrapper
        search = GoogleSerperAPIWrapper()
        return search.run(query)
    except Exception as e:
        return f"Search failed: {e}. (Make sure langchain-community and google-search-results are installed)"

# Lazy-loaded LLM instances
_llm = None
_router_llm = None
_justification_llm = None
_eval_llm = None
_comp_llm = None

def _get_llms():
    global _llm, _router_llm, _justification_llm, _eval_llm, _comp_llm
    if _llm is None:
        # transport = httpx.HTTPTransport(verify=False)
        _llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0,
            # transport=transport
        )
        _router_llm = _llm.bind_tools([RouterDecision])
        _justification_llm = _llm.bind_tools([JustificationDecision, serper_search])
        _eval_llm = _llm.bind_tools([EvaluatorDecision, serper_search])
        _comp_llm = _llm.bind_tools([ComplianceDecision, serper_search])
    return _router_llm, _justification_llm, _eval_llm, _comp_llm

def _get_context(user_meta):
    return {
        "user_role": user_meta.get("role", "Unknown"),
        "current_hardware": ", ".join(user_meta.get("current_hardware", [])),
        "current_software": ", ".join(user_meta.get("current_software", [])),
        "company_catalog": COMPANY_CATALOG
    }

def _handle_tools_loop(llm, sys_msg, messages, target_tool_name):
    """A loop to handle generic tools (like search) before outputting the final decision."""
    current_messages = [sys_msg] + messages
    while True:
        response = llm.invoke(current_messages)
        if not hasattr(response, "tool_calls") or not len(response.tool_calls):
            return None, response
            
        tool_call = response.tool_calls[0]
        name = tool_call["name"]
        
        if name == target_tool_name:
            # Yield final decision
            return tool_call.get("args", {}), response
            
        elif name == "serper_search":
            query = tool_call.get("args", {}).get("query", "")
            result = serper_search.invoke({"query": query})
            
            # Append interaction to chat history so the LLM sees it
            current_messages.append(response)
            current_messages.append(ToolMessage(tool_call_id=tool_call["id"], name=name, content=str(result)))
        else:
            # Unknown tool, break
            return None, response

def _extract_message_content(response):
    """Extract string content from response, safely handling list of dicts."""
    if not response or not hasattr(response, "content"):
        return str(response)
        
    content = response.content
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        # Extract all text blocks and join them
        text_parts = [item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"]
        if text_parts:
            return "\n".join(text_parts)
    return str(content)

def _extract_tool_args(response):
    """Safely extract tool call args from LLM response."""
    if hasattr(response, "tool_calls") and response.tool_calls and len(response.tool_calls) > 0:
        return response.tool_calls[0].get("args", {})
    return None


# ===== NODE 1: ROUTER =====
def router_node(state: AgentState):
    """Classify request as Software or Hardware."""
    router_llm, _, _, _ = _get_llms()
    messages = state["messages"]
    sys_msg = SystemMessage(content=ROUTER_PROMPT)
    
    response = router_llm.invoke([sys_msg] + messages)
    args = _extract_tool_args(response)
    
    if args:
        status = args.get("status", "")
        category = args.get("category") if status == "ROUTE_TO_EVAL" else None
        
        if status == "CLARIFICATION_NEEDED":
            msg = args.get("message_to_user", "Could you provide more details about what you need?")
        else:
            msg = f"Got it! You're requesting '{args.get('extracted_item', 'an item')}' ({category}). Before I evaluate this, I need to understand your business justification."
        
        return {
            "messages": [AIMessage(content=msg)],
            "router_output": args,
            "request_category": category,
            "active_agent": "router"
        }
    else:
        return {
            "messages": [AIMessage(content=_extract_message_content(response))],
            "router_output": {"status": "CLARIFICATION_NEEDED", "message_to_user": _extract_message_content(response)},
            "request_category": None,
            "active_agent": "router"
        }


# ===== NODE 2: JUSTIFICATION (NEW - RUNS BEFORE EVAL) =====
def justification_node(state: AgentState):
    """Demand and validate business justification before any evaluation."""
    _, justification_llm, _, _ = _get_llms()
    user_meta = state["user_metadata"]
    router_out = state.get("router_output", {})
    
    requested_item = router_out.get("extracted_item", "Unknown")
    category = state.get("request_category", "Unknown")
    
    current_assets = ", ".join(user_meta.get("current_software", []) + user_meta.get("current_hardware", []))
    
    sys_msg = SystemMessage(content=JUSTIFICATION_PROMPT.format(
        requested_item=requested_item,
        category=category,
        user_role=user_meta.get("role", "Unknown"),
        current_assets=current_assets
    ))
    
    args, response = _handle_tools_loop(justification_llm, sys_msg, state["messages"], "JustificationDecision")
    
    if args:
        status = args.get("status", "")
        if status == "NEEDS_MORE_INFO":
            msg = args.get("message_to_user", "Please explain why you need this for your work.")
        else:
            msg = f"Justification accepted: '{args.get('justification_summary', '')}'. Proceeding to {category} evaluation."
        
        return {
            "messages": [AIMessage(content=msg)],
            "justification_output": args,
            "justification_status": "ACCEPTED" if status == "JUSTIFIED" else "PENDING",
            "active_agent": "justification"
        }
    else:
        return {
            "messages": [AIMessage(content=_extract_message_content(response))],
            "justification_output": None,
            "justification_status": "PENDING",
            "active_agent": "justification"
        }


# ===== NODE 3A: SOFTWARE EVAL =====
def software_eval_node(state: AgentState):
    """Evaluate software requests for redundancy and tier alignment."""
    _, _, eval_llm, _ = _get_llms()
    ctx = _get_context(state["user_metadata"])
    justification = state.get("justification_output", {}).get("justification_summary", "Not provided")
    sys_msg = SystemMessage(content=SOFTWARE_EVAL_PROMPT.format(**ctx, justification=justification))
    
    args, response = _handle_tools_loop(eval_llm, sys_msg, state["messages"], "EvaluatorDecision")
    
    if args:
        status = args.get("status", "")
        if status == "REJECTED_OR_CLARIFICATION":
            msg = args.get("message_to_user", "We need to discuss this software choice further.")
        else:
            msg = f"✅ Software evaluation passed for '{args.get('item_to_provision', 'item')}'. Routing to compliance check."
        
        return {
            "messages": [AIMessage(content=msg)],
            "eval_output": args,
            "active_agent": "software_eval"
        }
    else:
        return {
            "messages": [AIMessage(content=_extract_message_content(response))],
            "eval_output": None,
            "active_agent": "software_eval"
        }


# ===== NODE 3B: HARDWARE EVAL =====
def hardware_eval_node(state: AgentState):
    """Evaluate hardware requests for tier alignment and missing components."""
    _, _, eval_llm, _ = _get_llms()
    ctx = _get_context(state["user_metadata"])
    justification = state.get("justification_output", {}).get("justification_summary", "Not provided")
    sys_msg = SystemMessage(content=HARDWARE_EVAL_PROMPT.format(**ctx, justification=justification))
    
    args, response = _handle_tools_loop(eval_llm, sys_msg, state["messages"], "EvaluatorDecision")
    
    if args:
        status = args.get("status", "")
        if status == "REJECTED_OR_CLARIFICATION":
            msg = args.get("message_to_user", "We need to discuss this hardware configuration further.")
        else:
            msg = f"✅ Hardware evaluation passed for '{args.get('item_to_provision', 'item')}'. Routing to compliance check."
        
        return {
            "messages": [AIMessage(content=msg)],
            "eval_output": args,
            "active_agent": "hardware_eval"
        }
    else:
        return {
            "messages": [AIMessage(content=_extract_message_content(response))],
            "eval_output": None,
            "active_agent": "hardware_eval"
        }


# ===== NODE 4: COMPLIANCE =====
def compliance_node(state: AgentState):
    """Check approved items against security and vendor policies."""
    _, _, _, comp_llm = _get_llms()
    eval_details = state.get("eval_output", {})
    item_to_check = eval_details.get("item_to_provision", "Unknown Item")
    
    # Read compliance policy from markdown file
    try:
        with open("compliance_policy.md", "r", encoding="utf-8") as f:
            policy_text = f.read()
    except Exception as e:
        policy_text = f"Error loading compliance policy: {e}. Defaulting to deny all."
        
    dynamic_prompt = f"You are the Cyber/Compliance Agent.\nYou review APPROVED requests from the Evaluation agents.\n\n{policy_text}\n\nUse the ComplianceDecision tool to output your decision."
    
    sys_msg = SystemMessage(content=dynamic_prompt)
    
    # Pass the entire conversation history so compliance can see user clarifications
    current_messages = state["messages"] + [HumanMessage(content=f"Please review this item for compliance: {item_to_check}")]
    
    args, response = _handle_tools_loop(comp_llm, sys_msg, current_messages, "ComplianceDecision")
    
    if args:
        status = args.get("status", "")
        if status == "REJECTED_POLICY_VIOLATION":
            msg = f"⛔ COMPLIANCE REJECTED: {args.get('policy_citation', 'Policy violation detected.')}. {args.get('message_to_user', '')}"
        elif status == "CLARIFICATION_NEEDED":
            msg = f"⚠️ COMPLIANCE CLARIFICATION: {args.get('message_to_user', 'I need more information about this item to verify compliance.')}"
        else:
            msg = f"✅ COMPLIANCE APPROVED: {args.get('policy_citation', 'All policies satisfied.')} Proceeding to provisioning."
        
        return {
            "messages": [AIMessage(content=msg)],
            "compliance_output": args,
            "active_agent": "compliance"
        }
    else:
        return {
            "messages": [AIMessage(content=_extract_message_content(response))],
            "compliance_output": None,
            "active_agent": "compliance"
        }


# ===== NODE 5: ACTION =====
def action_node(state: AgentState):
    """The final execution/provisioning step."""
    comp_out = state.get("compliance_output", {})
    eval_out = state.get("eval_output", {})
    
    item = eval_out.get("item_to_provision", "Unknown Item")
    action = comp_out.get("suggested_action", "Provision Item")
    
    # Update the mock DB / user metadata state
    category = state.get("request_category", "Hardware")
    user_meta = state.get("user_metadata", {})
    
    if category == "Software":
        if "current_software" not in user_meta:
            user_meta["current_software"] = []
        user_meta["current_software"].append(item)
    else:
        if "current_hardware" not in user_meta:
            user_meta["current_hardware"] = []
        user_meta["current_hardware"].append(item)
    
    action_msg = AIMessage(content=f"🚀 SYSTEM ACTION: Execute -> {action} for '{item}'. A ticket has been created and assigned to the IT procurement team. The item '{item}' has been added to your inventory.")
    
    return {
        "messages": [action_msg],
        "user_metadata": user_meta,
        "active_agent": "action"
    }
