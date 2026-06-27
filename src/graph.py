import sqlite3
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from src.state import SupportSystemState
from src.agents import (
    classify_intent_node,
    sales_support_node,
    technical_support_node,
    billing_support_node,
    account_support_node,
    memory_recall_node
)
from src.human_approval import human_approval_node, route_after_agent
from src.supervisor import supervisor_node
import src.memory as memory

def save_final_response_node(state: SupportSystemState) -> dict:
    """Saves the final supervisor-approved response into the custom SQLite database."""
    customer_id = state["customer_id"]
    final_response = state.get("final_response") or ""
    intent = state.get("intent") or "General"
    
    # Save the assistant response to SQLite database
    memory.save_interaction(customer_id, "assistant", final_response, intent=intent)
    
    return {"final_response": final_response}

def route_by_intent(state: SupportSystemState) -> str:
    """Routes the state to the specialized support agent based on classified intent."""
    intent = state.get("intent")
    if intent == "Sales":
        return "sales_agent"
    elif intent == "Technical":
        return "technical_agent"
    elif intent == "Billing":
        return "billing_agent"
    elif intent == "Account":
        return "account_agent"
    elif intent == "Memory":
        return "memory_recall"
    return "sales_agent"

def build_support_graph():
    """Builds and compiles the Customer Support Automation System LangGraph."""
    # 1. Initialize State Graph
    workflow = StateGraph(SupportSystemState)
    
    # 2. Add Nodes
    workflow.add_node("classify_intent", classify_intent_node)
    workflow.add_node("sales_agent", sales_support_node)
    workflow.add_node("technical_agent", technical_support_node)
    workflow.add_node("billing_agent", billing_support_node)
    workflow.add_node("account_agent", account_support_node)
    workflow.add_node("memory_recall", memory_recall_node)
    workflow.add_node("human_approval", human_approval_node)
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("save_final_response", save_final_response_node)
    
    # 3. Add Edges
    workflow.add_edge(START, "classify_intent")
    
    # Intent Routing Edge
    workflow.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "sales_agent": "sales_agent",
            "technical_agent": "technical_agent",
            "billing_agent": "billing_agent",
            "account_agent": "account_agent",
            "memory_recall": "memory_recall"
        }
    )
    
    # Human-in-the-loop or Supervisor Routing Edges
    workflow.add_conditional_edges(
        "sales_agent",
        route_after_agent,
        {
            "human_approval": "human_approval",
            "supervisor": "supervisor"
        }
    )
    workflow.add_conditional_edges(
        "technical_agent",
        route_after_agent,
        {
            "human_approval": "human_approval",
            "supervisor": "supervisor"
        }
    )
    workflow.add_conditional_edges(
        "billing_agent",
        route_after_agent,
        {
            "human_approval": "human_approval",
            "supervisor": "supervisor"
        }
    )
    workflow.add_conditional_edges(
        "account_agent",
        route_after_agent,
        {
            "human_approval": "human_approval",
            "supervisor": "supervisor"
        }
    )
    
    # Memory Recall bypasses approval (no transactions/actions are taken, just recall)
    workflow.add_edge("memory_recall", "supervisor")
    
    # Human Approval routing to Supervisor
    workflow.add_edge("human_approval", "supervisor")
    
    # Supervisor routing to Save & Finish
    workflow.add_edge("supervisor", "save_final_response")
    workflow.add_edge("save_final_response", END)
    
    # 4. Configure Checkpointer (SQLite)
    # We use a database file memory.db for storing graph state checkpoints
    conn = sqlite3.connect("memory.db", check_same_thread=False)
    checkpointer = SqliteSaver(conn)
    
    # Compile the graph with checkpointer and interrupt before human approval node
    app = workflow.compile(
        checkpointer=checkpointer,
        interrupt_before=["human_approval"]
    )
    
    return app
