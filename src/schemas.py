from pydantic import BaseModel, Field
from typing import Optional

class RouterDecision(BaseModel):
    """Output from the initial Router Agent."""
    status: str = Field(description="Must be exactly 'ROUTE_TO_EVAL' if request is clear, or 'CLARIFICATION_NEEDED' if the prompt makes zero sense.")
    category: str = Field(description="Must be 'Software' or 'Hardware'.")
    extracted_item: str = Field(description="The primary item they are asking for.")
    message_to_user: Optional[str] = Field(description="Message if clarification is needed.")

class JustificationDecision(BaseModel):
    """Output from the Business Justification Agent."""
    status: str = Field(description="Must be exactly 'JUSTIFIED' if user gave a solid business reason, or 'NEEDS_MORE_INFO' if vague.")
    justification_summary: str = Field(description="A 1-2 sentence summary of the user's business justification.")
    message_to_user: Optional[str] = Field(description="If NEEDS_MORE_INFO, the follow-up question to ask the user.")

class EvaluatorDecision(BaseModel):
    """Output from the Software or Hardware Evaluation Agents."""
    status: str = Field(description="Must be exactly 'APPROVED_FOR_COMPLIANCE' or 'REJECTED_OR_CLARIFICATION'.")
    justification_summary: str = Field(description="Why this item is valid based on role/tier/redundancy.")
    item_to_provision: str = Field(description="The final standard item agreed upon (may be different than requested if an alternative was proposed).")
    message_to_user: Optional[str] = Field(description="Message asking user for justification, warning about tier limits, or proposing a native alternative.")

class ComplianceDecision(BaseModel):
    """Output from the Compliance/Security gatekeeper Agent."""
    status: str = Field(description="Must be exactly 'APPROVED_FOR_EXECUTION' or 'REJECTED_POLICY_VIOLATION'. NEVER 'CLARIFICATION_NEEDED'.")
    policy_citation: str = Field(description="The specific string or rule evaluated.")
    suggested_action: str = Field(description="e.g., 'Provision via Okta' or 'Route to procurement desk'")
    message_to_user: Optional[str] = Field(description="If rejected, the policy explanation given to user.")
