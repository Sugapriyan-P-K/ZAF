from langgraph.graph import StateGraph, START, END
from src.state import AgentState
from src.nodes import (
    router_node, justification_node, 
    software_eval_node, hardware_eval_node, 
    compliance_node, action_node
)

# ===== ROUTING FUNCTIONS =====

def route_from_triage(state: AgentState):
    router_out = state.get("router_output", {})
    if not router_out:
        return "end"
    if router_out.get("status") == "CLARIFICATION_NEEDED":
        return "end"
    # If the request is clear, send to justification FIRST
    return "justification"

def route_from_justification(state: AgentState):
    just_out = state.get("justification_output", {})
    if not just_out:
        return "end"
    if just_out.get("status") == "NEEDS_MORE_INFO":
        return "end" # Back to user for more info
    # Justified! Route to the correct eval agent based on category
    category = state.get("request_category")
    if category == "Software":
        return "software"
    elif category == "Hardware":
        return "hardware"
    return "end"

def route_from_eval(state: AgentState):
    eval_out = state.get("eval_output", {})
    if not eval_out:
        return "end"
    if eval_out.get("status") == "APPROVED_FOR_COMPLIANCE":
        return "compliance"
    return "end" 

def route_from_compliance(state: AgentState):
    comp_out = state.get("compliance_output", {})
    if not comp_out:
        return "end"
    if comp_out.get("status") == "APPROVED_FOR_EXECUTION":
        return "execute"
    return "end"

# ===== BUILD GRAPH =====

workflow = StateGraph(AgentState)

# Add all nodes
workflow.add_node("Router", router_node)
workflow.add_node("Justification", justification_node)
workflow.add_node("SoftwareEval", software_eval_node)
workflow.add_node("HardwareEval", hardware_eval_node)
workflow.add_node("Compliance", compliance_node)
workflow.add_node("Action", action_node)

# Entry
workflow.add_edge(START, "Router")

# Router -> Justification (or back to user)
workflow.add_conditional_edges(
    "Router",
    route_from_triage,
    {
        "justification": "Justification",
        "end": END
    }
)

# Justification -> Software/Hardware Eval (or back to user)
workflow.add_conditional_edges(
    "Justification",
    route_from_justification,
    {
        "software": "SoftwareEval",
        "hardware": "HardwareEval",
        "end": END
    }
)

# Eval -> Compliance (or back to user)
workflow.add_conditional_edges(
    "SoftwareEval",
    route_from_eval,
    {"compliance": "Compliance", "end": END}
)
workflow.add_conditional_edges(
    "HardwareEval",
    route_from_eval,
    {"compliance": "Compliance", "end": END}
)

# Compliance -> Action (or reject)
workflow.add_conditional_edges(
    "Compliance",
    route_from_compliance,
    {"execute": "Action", "end": END}
)

workflow.add_edge("Action", END)

# Compile
app = workflow.compile()
