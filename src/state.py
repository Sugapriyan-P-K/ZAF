import os
from typing import Annotated, TypedDict, List, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """The state of the multi-agent system."""
    messages: Annotated[List[BaseMessage], add_messages]
    
    # Context / Environment
    user_metadata: dict
    
    # Routing State
    active_agent: str # "router", "justification", "software_eval", "hardware_eval", "compliance", "action"
    request_category: Optional[str] # "Software" or "Hardware"
    
    # Justification State
    justification_status: Optional[str] # "PENDING", "ACCEPTED", "REJECTED"
    
    # Agent Communication State
    router_output: Optional[dict]
    justification_output: Optional[dict]
    eval_output: Optional[dict]
    compliance_output: Optional[dict]
