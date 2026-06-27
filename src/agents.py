from src.state import SupportSystemState
from src.llm import query_llm
from src.rag import retrieve_context
import src.memory as memory

def classify_intent_node(state: SupportSystemState) -> dict:
    """
    Classifies the user query intent. Also retrieves the customer's name from SQLite
    if it is already stored, or extracts it if mentioned in the query.
    """
    query = state["query"]
    customer_id = state["customer_id"]
    
    # 1. Check if name is mentioned in the query and save it
    extracted_name = memory.extract_name(query)
    if extracted_name:
        memory.save_customer_name(customer_id, extracted_name)
        customer_name = extracted_name
    else:
        # Check SQLite for existing name
        customer_name = memory.get_customer_name(customer_id)
        
    # 2. Query LLM to classify intent
    system_prompt = (
        "You are an Intent Classification system for ABC Technologies customer support.\n"
        "Your task is to classify the user query into exactly one of the following departments:\n"
        "- Sales: Product information, subscription plans, pricing details.\n"
        "- Technical: Application errors, installation issues, login problems, configurations.\n"
        "- Billing: Invoice requests, payment issues, refund requests.\n"
        "- Account: Password reset, profile updates, account activation/deactivation.\n"
        "- Memory: Queries asking about their own past interactions (e.g., 'What was my previous issue?').\n\n"
        "Respond with EXACTLY one word from: Sales, Technical, Billing, Account, Memory."
    )
    
    intent_str = query_llm(system_prompt, query)
    
    # Clean intent string
    intent = "Sales"
    for possible in ["Sales", "Technical", "Billing", "Account", "Memory"]:
        if possible.lower() in intent_str.lower():
            intent = possible
            break
            
    # Save the user query to sqlite memory
    memory.save_interaction(customer_id, "user", query, intent=intent)

    return {
        "intent": intent,
        "customer_name": customer_name
    }

def sales_support_node(state: SupportSystemState) -> dict:
    """Handles Sales-related queries by retrieving Pricing/FAQ info."""
    query = state["query"]
    name_prefix = f"Hello {state['customer_name']}, " if state.get("customer_name") else ""
    
    # Retrieve RAG context
    context_list = retrieve_context(query)
    context_str = "\n---\n".join(context_list)
    
    system_prompt = (
        "You are a Sales Support Agent for ABC Technologies.\n"
        "You handle product information, pricing, and subscription plans.\n"
        "Always use the retrieved context below to answer accurately. Do not make up facts.\n"
        "Be polite, professional, and friendly.\n"
        f"Greeting format: Start your response with '{name_prefix}' if it is not empty."
    )
    
    user_prompt = f"Retrieved Context:\n{context_str}\n\nUser Query: {query}"
    draft = query_llm(system_prompt, user_prompt)
    
    return {
        "draft_response": draft,
        "retrieved_context": context_list,
        "requires_approval": False
    }

def technical_support_node(state: SupportSystemState) -> dict:
    """Handles Technical queries like app crashes and login configurations."""
    query = state["query"]
    name_prefix = f"Hello {state['customer_name']}, " if state.get("customer_name") else ""
    
    # Retrieve RAG context
    context_list = retrieve_context(query)
    context_str = "\n---\n".join(context_list)
    
    system_prompt = (
        "You are a Technical Support Agent for ABC Technologies.\n"
        "You handle application errors, troubleshooting, login issues, and installation configuration.\n"
        "Use the retrieved technical manual or FAQ context below to provide step-by-step instructions.\n"
        "Be helpful, precise, and polite.\n"
        f"Greeting format: Start your response with '{name_prefix}' if it is not empty."
    )
    
    user_prompt = f"Retrieved Context:\n{context_str}\n\nUser Query: {query}"
    draft = query_llm(system_prompt, user_prompt)
    
    # Check if request requires escalation/management approval
    requires_approval = False
    if any(w in query.lower() for w in ["escalate", "manager", "management", "director"]):
        requires_approval = True
        
    return {
        "draft_response": draft,
        "retrieved_context": context_list,
        "requires_approval": requires_approval
    }

def billing_support_node(state: SupportSystemState) -> dict:
    """Handles Billing queries. Flags refund and compensation requests for approval."""
    query = state["query"]
    name_prefix = f"Hello {state['customer_name']}, " if state.get("customer_name") else ""
    
    # Retrieve RAG context
    context_list = retrieve_context(query)
    context_str = "\n---\n".join(context_list)
    
    system_prompt = (
        "You are a Billing Support Agent for ABC Technologies.\n"
        "You handle invoices, payments, refunds, and subscriptions.\n"
        "Refer to the refund policies in the retrieved context.\n"
        "For refunds, draft a response explaining the policy and note that the request has been submitted to a human supervisor for approval.\n"
        f"Greeting format: Start your response with '{name_prefix}' if it is not empty."
    )
    
    user_prompt = f"Retrieved Context:\n{context_str}\n\nUser Query: {query}"
    draft = query_llm(system_prompt, user_prompt)
    
    # Determine if this query requires human approval
    requires_approval = False
    high_risk_keywords = ["refund", "cancel", "compensation", "credit", "chargeback"]
    if any(w in query.lower() for w in high_risk_keywords):
        requires_approval = True
        
    return {
        "draft_response": draft,
        "retrieved_context": context_list,
        "requires_approval": requires_approval
    }

def account_support_node(state: SupportSystemState) -> dict:
    """Handles Account-related queries. Flags account closure for approval."""
    query = state["query"]
    name_prefix = f"Hello {state['customer_name']}, " if state.get("customer_name") else ""
    
    # Retrieve RAG context
    context_list = retrieve_context(query)
    context_str = "\n---\n".join(context_list)
    
    system_prompt = (
        "You are an Account Support Agent for ABC Technologies.\n"
        "You handle password resets, profile updates, and account activations/deactivations.\n"
        "Always use the retrieved context. For account closures, draft a response noting that the request requires supervisor approval.\n"
        f"Greeting format: Start your response with '{name_prefix}' if it is not empty."
    )
    
    user_prompt = f"Retrieved Context:\n{context_str}\n\nUser Query: {query}"
    draft = query_llm(system_prompt, user_prompt)
    
    # Determine if this query requires human approval (closure requests)
    requires_approval = False
    if any(w in query.lower() for w in ["close", "delete", "termination", "closure"]):
        requires_approval = True
        
    return {
        "draft_response": draft,
        "retrieved_context": context_list,
        "requires_approval": requires_approval
    }

def memory_recall_node(state: SupportSystemState) -> dict:
    """Handles memory queries by retrieving conversation history from SQLite."""
    customer_id = state["customer_id"]
    customer_name = state.get("customer_name")
    name_prefix = f"Hello {customer_name}, " if customer_name else ""
    
    # Query database for previous user issues
    previous_issues = memory.get_previous_issues(customer_id)
    
    if not previous_issues:
        response = (
            f"{name_prefix}I couldn't find any previous support issues in your history. "
            "Is there something specific you'd like help with?"
        )
    else:
        # Format the list of previous issues
        history_list = []
        # Filter duplicates to avoid repeating the same issue
        seen_queries = set()
        for issue in previous_issues:
            q = issue["query"]
            if q not in seen_queries:
                seen_queries.add(q)
                history_list.append(f"'{q}' (routed to {issue['intent']} department)")
                
        history_str = "; ".join(history_list[:3]) # Limit to top 3
        response = (
            f"{name_prefix}according to my records, your previous support issue(s) was: {history_str}. "
            "Please let me know if you need further help with any of these!"
        )
        
    return {
        "draft_response": response,
        "retrieved_context": [],
        "requires_approval": False
    }
