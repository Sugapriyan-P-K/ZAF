import os
import sys
import ssl

# Fix UnicodeError on Windows terminals
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# Fix SSL in corporate environments - must be set before any imports that use SSL
os.environ["GRPC_SSL_CIPHER_SUITES"] = "HIGH+ECDSA:HIGH+RSA"

from dotenv import load_dotenv
load_dotenv()

import json
from langchain_core.messages import HumanMessage, AIMessage
from src.graph import app
from src.mock_db import MOCK_USERS

def print_agent_message(speaker: str, msg: str):
    colors = {
        "Router": "\033[93m",       # Yellow
        "Justification": "\033[33m", # Orange-ish
        "SoftwareEval": "\033[96m", # Cyan
        "HardwareEval": "\033[95m", # Magenta
        "Compliance": "\033[91m",   # Red
        "Action": "\033[92m\033[1m" # Green Bold
    }
    color = colors.get(speaker, "\033[94m")
    print(f"\n{color}[{speaker}]:\033[0m {msg}\n")

def run_chat():
    print("==============================================")
    print("Multi-Agent Understanding-Based IT System")
    print("  Flow: Router -> Justification -> Eval")
    print("         -> Compliance -> Provisioning")
    print("==============================================\n")
    
    print("Select a mock user profile to test with:")
    for username, data in MOCK_USERS.items():
        print(f" - {username} ({data['role']})")
        
    username = input("\nEnter username (e.g., alice): ").strip().lower()
    
    if username not in MOCK_USERS:
        print("User not found in Mock DB. Defaulting to 'alice'.")
        username = "alice"
        
    user_metadata = MOCK_USERS[username]
    print(f"\nLogged in as {username.capitalize()} ({user_metadata['role']})")
    
    # Initialize the graph state
    current_state = {
        "messages": [],
        "user_metadata": user_metadata,
        "active_agent": "None",
        "request_category": None,
        "justification_status": None,
        "router_output": None,
        "justification_output": None,
        "eval_output": None,
        "compliance_output": None
    }
    
    print_agent_message("System", "Hello! I am your AI IT Agent. What do you need today?")
    
    while True:
        try:
            user_input = input("\033[92m[You]:\033[0m ")
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                break
                
            if not user_input.strip():
                continue
            
            current_state["messages"].append(HumanMessage(content=user_input))
            
            print("\n... Multi-Agent Graph is Thinking ...")
            
            result_state = app.invoke(current_state)
            current_state = result_state
            
            last_message = result_state["messages"][-1]
            active_agent_name = result_state.get("active_agent", "Agent")
            
            agent_map = {
                "router": "Router",
                "justification": "Justification",
                "software_eval": "SoftwareEval",
                "hardware_eval": "HardwareEval",
                "compliance": "Compliance",
                "action": "Action"
            }
            display_name = agent_map.get(active_agent_name, "System")
            
            print_agent_message(display_name, last_message.content)
            print(f"\033[90m(Graph Route Finaled at node: {display_name})\033[0m")
                 
        except KeyboardInterrupt:
             print("\nExiting chat...")
             break
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            import traceback
            traceback.print_exc()
            break

if __name__ == "__main__":
    if not os.environ.get("GOOGLE_API_KEY"):
         print("ERROR: GOOGLE_API_KEY environment variable is not set.")
         exit(1)
         
    run_chat()
