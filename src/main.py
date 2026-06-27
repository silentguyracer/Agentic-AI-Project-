import sys
import os
import time

# Reconfigure stdout to use UTF-8 on Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Ensure src is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graph import build_support_graph

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    clear_screen()
    print("================================================================================")
    print("         ABC TECHNOLOGIES - CUSTOMER SUPPORT AGENT SYSTEM (LANGGRAPH)")
    print("================================================================================")
    print("  This interactive CLI simulates a customer support system with memory, RAG,")
    print("  multi-agent routing, and a Human-in-the-Loop approval process.")
    print("  - Type 'exit' or 'quit' to close.")
    print("  - To simulate a new session/customer, type '/new'.")
    print("================================================================================")
    
    # 1. Compile support graph
    app = build_support_graph()
    
    # 2. Set up initial conversation parameters
    customer_id = "david_interactive_99"
    config = {"configurable": {"thread_id": customer_id}}
    
    print(f"\n[System] Session started. Customer ID: '{customer_id}'")
    
    while True:
        try:
            query = input("\nCustomer: ").strip()
            if not query:
                continue
                
            if query.lower() in ["exit", "quit"]:
                print("Exiting customer support system. Goodbye!")
                break
                
            if query.lower() == "/new":
                customer_id = f"customer_{int(time.time())}"
                config = {"configurable": {"thread_id": customer_id}}
                print(f"\n[System] Cleared session. New Customer ID: '{customer_id}'")
                continue
                
            # Initialize state inputs for the query
            inputs = {
                "customer_id": customer_id,
                "query": query,
                "history": [],
                "retrieved_context": [],
                "requires_approval": False,
                "approval_status": None,
                "draft_response": None,
                "supervisor_feedback": None,
                "final_response": None
            }
            
            # Run graph until completion or interrupt
            state = None
            for event in app.stream(inputs, config, stream_mode="values"):
                state = event
                
            # Check if execution paused before human_approval
            current_state = app.get_state(config)
            
            if current_state.next and "human_approval" in current_state.next:
                print("\n" + "!" * 50)
                print("⚠️  [HUMAN APPROVAL INTERRUPT - HIGH RISK REQUEST DETECTED]")
                print(f"  • Classified Department : {state.get('intent')}")
                print(f"  • Draft Response        : \"{state.get('draft_response')}\"")
                print("!" * 50)
                
                decision = ""
                while decision not in ["a", "r", "m"]:
                    decision = input("\n[Supervisor Action] Choose (a)pprove, (r)eject, or (m)odify response: ").strip().lower()
                
                if decision == "a":
                    app.update_state(config, {"approval_status": "approved"}, as_node="human_approval")
                    print("[System] Supervisor approved request. Resuming...")
                elif decision == "r":
                    app.update_state(config, {"approval_status": "rejected"}, as_node="human_approval")
                    print("[System] Supervisor rejected request. Resuming...")
                elif decision == "m":
                    custom_text = input("Enter modified response text to append/replace: ").strip()
                    app.update_state(
                        config, 
                        {"approval_status": "modified", "draft_response": custom_text}, 
                        as_node="human_approval"
                    )
                    print("[System] Supervisor modified request. Resuming...")
                    
                # Resume execution from the interrupt point
                for event in app.stream(None, config, stream_mode="values"):
                    state = event
                    
            # Print Final Response
            print("\n--------------------------------------------------------------------------------")
            print(f"Department Routing : {state.get('intent')}")
            print(f"Customer Name      : {state.get('customer_name') or 'Not provided'}")
            print(f"RAG Documents      : {[d.splitlines()[0] for d in state.get('retrieved_context', [])]}")
            print(f"\nFinal Response:\n\"\"\"\n{state.get('final_response')}\n\"\"\"")
            print("--------------------------------------------------------------------------------")
            
        except KeyboardInterrupt:
            print("\nExiting. Goodbye!")
            break
        except Exception as e:
            print(f"\n[Error] An error occurred: {e}")

if __name__ == "__main__":
    main()
