from typing import TypedDict, List, Dict, Any, Optional

class SupportSystemState(TypedDict):
    """
    Defines the state structure for the Customer Support Automation System.
    """
    customer_id: str                      # Unique identifier for the customer
    customer_name: Optional[str]          # Customer's name, retrieved from SQLite or query
    query: str                            # The current customer query
    history: List[Dict[str, str]]         # Previous chat history (list of role/content dicts)
    intent: Optional[str]                 # Classified intent (Sales, Technical, Billing, Account, Memory)
    retrieved_context: List[str]          # Snippets retrieved from RAG knowledge base
    draft_response: Optional[str]         # Generated response draft before approval/supervision
    requires_approval: bool               # Flag indicating if this is a high-risk request needing human review
    approval_status: Optional[str]        # 'approved', 'rejected', or 'modified' (set by human)
    supervisor_feedback: Optional[str]    # Feedback or corrections from the supervisor agent
    final_response: Optional[str]         # The final, checked response sent back to the customer
