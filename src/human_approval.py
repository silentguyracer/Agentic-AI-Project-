from src.state import SupportSystemState

def human_approval_node(state: SupportSystemState) -> dict:
    """
    Processes the decision made by the human supervisor.
    The actual pausing of the graph happens via LangGraph interrupts,
    and this node executes once resumed with the approval status set.
    """
    status = state.get("approval_status")
    draft = state.get("draft_response") or ""
    
    if status == "approved":
        # Supervisor approved, append confirmation note
        updated_response = f"{draft}\n\n[Transaction Status: Approved by Human Supervisor]"
        return {"draft_response": updated_response}
        
    elif status == "rejected":
        # Supervisor rejected the request
        rejection_msg = (
            "I apologize, but after review, we are unable to process your request at this time. "
            "If you believe this is in error, please contact management for manual resolution."
            "\n\n[Transaction Status: Rejected by Human Supervisor]"
        )
        return {"draft_response": rejection_msg}
        
    elif status == "modified":
        # Supervisor provided a modified/custom response
        return {"draft_response": f"{draft}\n\n[Transaction Status: Approved with Modifications by Human Supervisor]"}
        
    # Fallback if resumed without status (should not happen in production)
    return {"draft_response": f"{draft}\n\n[Transaction Status: Pending Supervisor Review]"}

def route_after_agent(state: SupportSystemState) -> str:
    """
    Conditional edge router that checks if the request requires human supervisor approval.
    """
    if state.get("requires_approval", False):
        return "human_approval"
    return "supervisor"
