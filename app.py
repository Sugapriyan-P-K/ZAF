import streamlit as st
import os
import ssl
from dotenv import load_dotenv

# Fix SSL in corporate environments
os.environ["GRPC_SSL_CIPHER_SUITES"] = "HIGH+ECDSA:HIGH+RSA"

load_dotenv()

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from src.graph import app
from src.mock_db import MOCK_USERS

st.set_page_config(page_title="IT AI Agent", layout="wide")

# Session state initialization
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "debug_logs" not in st.session_state:
    st.session_state.debug_logs = []

if "system_state" not in st.session_state:
    default_user = "alice"
    st.session_state.system_state = {
        "messages": [],
        "user_metadata": MOCK_USERS[default_user].copy(),
        "active_agent": "None",
        "request_category": None,
        "justification_status": None,
        "router_output": None,
        "justification_output": None,
        "eval_output": None,
        "compliance_output": None
    }

def add_log(agent: str, message: str):
    st.session_state.debug_logs.append({"agent": agent, "message": message})

col1, col2 = st.columns([2, 1])

with col1:
    st.title("IT Procurement & Support Agent")
    st.write(f"Logged in as: **Alice** ({st.session_state.system_state['user_metadata']['role']})")
    st.write(f"Current Hardware: {', '.join(st.session_state.system_state['user_metadata']['current_hardware'])}")
    
    # Display chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            
    # Chat Input
    if prompt := st.chat_input("What do you need? (e.g., 'I want an RTX 3060')"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # Call Graph
        st.session_state.system_state["messages"].append(HumanMessage(content=prompt))
        
        with st.spinner("AI is thinking..."):
            try:
                result_state = app.invoke(st.session_state.system_state)
                st.session_state.system_state = result_state
                
                last_message = result_state["messages"][-1]
                active_agent = result_state.get("active_agent", "Agent")
                
                agent_map = {
                    "router": "Router",
                    "justification": "Justification",
                    "software_eval": "SoftwareEval",
                    "hardware_eval": "HardwareEval",
                    "compliance": "Compliance",
                    "action": "Action"
                }
                display_name = agent_map.get(active_agent, "System")
                
                # Update display
                response_content = last_message.content
                st.session_state.messages.append({"role": "assistant", "content": response_content})
                
                with st.chat_message("assistant"):
                    st.markdown(response_content)
                    st.caption(f"Graph Path Finalized at: {display_name}")
                
                # Add to debug log
                add_log(display_name, response_content)
                
                # Check for intermediate tool calls or agent thoughts based on context
                if len(result_state["messages"]) > len(st.session_state.messages):
                    for m in result_state["messages"][-3:-1]:  # Just grab the last few before the final
                         if isinstance(m, ToolMessage):
                             add_log("Tool", f"Executed {m.name}: {m.content[:200]}...")
                         elif isinstance(m, AIMessage) and hasattr(m, 'tool_calls') and m.tool_calls:
                             add_log("Agent Thought", f"Calling tool: {m.tool_calls[0]['name']}")
                             
            except Exception as e:
                st.error(f"Error processing request: {e}")

with col2:
    st.header("Debug Logs")
    st.caption("Agent interaction traces and tool calls:")
    
    for log in reversed(st.session_state.debug_logs):
        with st.expander(f"{log['agent']} Execution"):
            st.write(log['message'])
    
    st.divider()
    st.write("State Dump")
    st.json({k: v for k,v in st.session_state.system_state.items() if k != 'messages'})
