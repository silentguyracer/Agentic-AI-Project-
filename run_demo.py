import sys
import os
import time

# Reconfigure stdout to use UTF-8 on Windows consoles to prevent UnicodeEncodeError
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Ensure current directory is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.graph import build_support_graph

def print_separator(char="=", length=80):
    print(char * length)

def main():
    print_separator("=", 80)
    print("      ABC TECHNOLOGIES - CUSTOMER SUPPORT GRAPH WORKFLOW DEMONSTRATION")
    print_separator("=", 80)
    
    # 1. Build the compiled LangGraph workflow
    app = build_support_graph()
    
    # 2. Define the sample customer conversation queries
    queries = [
        {
            "query": "What are the pricing plans available for your software?",
            "description": "Sales Query - expected to route to Sales Support",
            "name": "David" # Simulate customer introducing himself
        },
        {
            "query": "I forgot my account password.",
            "description": "Account Query - expected to route to Account Support",
        },
        {
            "query": "My application crashes whenever I upload a file.",
            "description": "Technical Query - expected to route to Technical Support",
        },
        {
            "query": "I need a refund for my annual subscription.",
            "description": "Billing Query - expected to require human approval",
        },
        {
            "query": "What was my previous support issue?",
            "description": "Memory Recall Query - expected to bypass routing and retrieve past issues",
        }
    ]
    
    # Conversation thread config
    customer_id = "customer_david_123"
    config = {"configurable": {"thread_id": customer_id}}
    
    for i, q_info in enumerate(queries, 1):
        query_text = q_info["query"]
        desc = q_info["description"]
        
        # If David's name is set in the metadata, prepend a name introduction to simulate name storage
        if q_info.get("name"):
            query_text = f"My name is {q_info['name']}. " + query_text
            
        print(f"\n--- QUERY {i}: '{query_text}' ---")
        print(f"Description: {desc}")
        print_separator("-", 60)
        
        # Initialize inputs
        inputs = {
            "customer_id": customer_id,
            "query": query_text,
            "history": [],
            "retrieved_context": [],
            "requires_approval": False,
            "approval_status": None,
            "draft_response": None,
            "supervisor_feedback": None,
            "final_response": None
        }
        
        # Run graph
        print("[System] Starting graph execution...")
        
        # First run (it might stop at human_approval interrupt)
        state = None
        events = app.stream(inputs, config, stream_mode="values")
        for event in events:
            state = event
            
        # Check if the graph is interrupted (paused before human_approval)
        current_state = app.get_state(config)
        
        if current_state.next and "human_approval" in current_state.next:
            print("\n[INTERRUPT] Graph execution paused for Human-in-the-Loop review!")
            print(f"  • Classified Department: {state.get('intent')}")
            print(f"  • Draft Response: {state.get('draft_response')}")
            print("  • Reason: High-risk operation detected (Refund/Cancellation/Account closure/Compensation/Escalation)")
            
            # Simulate supervisor approval action (approve)
            print("\n[SUPERVISOR ACTION] Reviewing request...")
            time.sleep(1)
            print("  -> Supervisor Action: APPROVED")
            
            # Update state with approval details
            app.update_state(
                config, 
                {"approval_status": "approved"}, 
                as_node="human_approval"
            )
            
            # Resume graph execution
            print("[System] Resuming graph execution...")
            events = app.stream(None, config, stream_mode="values")
            for event in events:
                state = event
                
        # Print final execution results
        print_separator(".", 50)
        print("Final Response State:")
        print(f"  • Identified Customer Name : {state.get('customer_name')}")
        print(f"  • Classified Intent        : {state.get('intent')}")
        print(f"  • Requires Human Approval   : {state.get('requires_approval')}")
        print(f"  • Human Approval Status    : {state.get('approval_status')}")
        
        # Print retrieved context (RAG)
        context = state.get("retrieved_context", [])
        if context:
            print("  • Retrieved Documents (RAG):")
            for c in context:
                lines = c.split("\n")
                source = lines[0]
                body = lines[2] if len(lines) > 2 else lines[1]
                print(f"      - {source}: \"{body[:80]}...\"")
        else:
            print("  • Retrieved Documents (RAG): None")
            
        print(f"  • Final Response Sent to Customer:\n")
        print(f"\"\"\"\n{state.get('final_response')}\n\"\"\"")
        print_separator("-", 80)
        time.sleep(0.5)
        
    print("\nDemonstration complete! Database 'support_memory.db' and checkpointer table are fully populated.")

if __name__ == "__main__":
    main()
