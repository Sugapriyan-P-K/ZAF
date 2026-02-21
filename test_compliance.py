import os
from dotenv import load_dotenv
load_dotenv()
from src.nodes import compliance_node
from langchain_core.messages import HumanMessage
from src.state import AgentState

state = {
    "messages": [HumanMessage(content="I want RTX 3060")],
    "user_metadata": {
        "role": "Frontend Developer",
        "current_hardware": ["Dell Laptop"],
        "current_software": ["VS Code", "Figma"]
    },
    "eval_output": {
        "item_to_provision": "RTX 3060"
    }
}

try:
    res = compliance_node(state)
    print("Success:", res)
except Exception as e:
    import traceback
    traceback.print_exc()
