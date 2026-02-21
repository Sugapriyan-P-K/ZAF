import os
from dotenv import load_dotenv
load_dotenv()
from src.graph import app
from langchain_core.messages import HumanMessage

state = {
    "messages": [HumanMessage(content="I want rtx 3060 to generate images needed for the website, currently I can run image generate models on my work machine")],
    "user_metadata": {
        "role": "Frontend Developer",
        "current_hardware": ["Dell Laptop"],
        "current_software": ["VS Code", "Figma"]
    }
}
res = app.invoke(state)
print("--- After initial request ---")
print("Response:", res['messages'][-1].content)
print("Router Output:", res.get('router_output'))
print("Justification Output:", res.get('justification_output'))

state = res

state['messages'].append(HumanMessage(content="I need to run stable diffusion locally to generate assets for our new product landing page quickly without relying on external cloud APIs which are slow and expensive."))
print("\n--- After justification ---")
res2 = app.invoke(state)
print("Response:", res2['messages'][-1].content)
print("Router Output:", res2.get('router_output'))
print("Justification Output:", res2.get('justification_output'))
print("Active Agent:", res2.get('active_agent'))
