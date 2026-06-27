from src.state import SupportSystemState
from src.llm import query_llm

def supervisor_node(state: SupportSystemState) -> dict:
    """
    Supervisor agent that validates the support agent's draft response.
    Checks for:
    - Politeness and professionalism.
    - Factual alignment with retrieved RAG context.
    - Completeness in addressing the customer's query.
    If satisfactory, returns the response. Otherwise, refines and improves it.
    """
    query = state["query"]
    draft = state.get("draft_response") or ""
    context_list = state.get("retrieved_context", [])
    context_str = "\n---\n".join(context_list) if context_list else "No RAG context retrieved."
    
    system_prompt = (
        "You are a Quality Assurance Supervisor for ABC Technologies Customer Support.\n"
        "Your task is to validate and refine the support draft response.\n"
        "Make sure the response:\n"
        "1. Is polite, professional, and friendly.\n"
        "2. Is factually consistent with the retrieved document context. Do not invent details.\n"
        "3. Directly and completely answers the customer's question.\n\n"
        "If the response is already excellent, keep it as is (or prefix with minor polish).\n"
        "If the response lacks detail or needs improvement, rewrite it to be perfect.\n"
        "Ensure any existing supervisor approval stamps or status annotations are preserved."
    )
    
    user_prompt = (
        f"Retrieved Document Context:\n{context_str}\n\n"
        f"Customer Query: {query}\n\n"
        f"Draft Response: {draft}"
    )
    
    final_response = query_llm(system_prompt, user_prompt)
    
    # Strip any prefix like "VALIDATED: " if our mock/LLM added it
    if final_response.startswith("VALIDATED: "):
        final_response = final_response.replace("VALIDATED: ", "", 1)
        
    return {
        "final_response": final_response,
        "supervisor_feedback": "Response approved and finalized."
    }
