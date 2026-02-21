import os
from dotenv import load_dotenv
load_dotenv()
from src.nodes import hardware_eval_node, compliance_node
from langchain_core.messages import HumanMessage, AIMessage
from src.state import AgentState

state = {
    "messages": [
        HumanMessage(content="I want an RTX 3060 to generate 3D models for the company website using Blender, and my current MacBook crashes when I try."),
        AIMessage(content="Got it! You're requesting 'RTX 3060' (Hardware). Before I evaluate this, I need to understand your business justification."),
        HumanMessage(content="I complex animate scenes every hour or so, it's in the design spec"),
        AIMessage(content="Justification accepted: 'The user wants an RTX 3060 to generate 3D models due to frequent crashes on their current MacBook.'. Proceeding to Hardware evaluation."),
        HumanMessage(content="yes I have") # Simulate having a PC
    ],
    "user_metadata": {
        "role": "Frontend Developer",
        "current_hardware": ["Custom PC", "MacBook Air M2 8GB RAM"],
        "current_software": ["VS Code", "Figma"]
    },
    "request_category": "Hardware",
    "justification_output": {
        "justification_summary": "User needs an RTX 3060 to generate 3D models because their Macbook crashes."
    },
    "router_output": {
        "extracted_item": "RTX 3060"
    }
}

print("--- Running Hardware Eval ---")
res = hardware_eval_node(state)
print(res['messages'][-1].content.encode('cp1252', errors='replace').decode('cp1252'))
print("Eval Output:", res.get('eval_output'))

if res.get('eval_output', {}).get('status') == "APPROVED_FOR_COMPLIANCE":
    state.update(res)
    print("\n--- Running Compliance ---")
    comp_res = compliance_node(state)
    print(comp_res['messages'][-1].content.encode('cp1252', errors='replace').decode('cp1252'))
    print("Compliance Output:", comp_res.get('compliance_output'))

