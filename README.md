# AI-Powered Customer Support Automation System (using LangGraph)

This project is a state-of-the-art AI-Powered Customer Support Automation System built using **LangGraph**, **LangChain**, and **SQLite**. It resolves a variety of customer issues by automatically classifying customer intents, retrieving information from indexed company documents (RAG), checking for high-risk operations to trigger human-in-the-loop review, and validating all output using a Supervisor agent.

---

## Key Features

1. **Multi-Agent Architecture**: Built with LangGraph utilizing specialized support nodes:
   - **Sales Agent**: Handles product information and subscription plans.
   - **Technical Agent**: Diagnoses application errors, configurations, and crashes.
   - **Billing Agent**: Processes payment queries, invoice requests, and refunds.
   - **Account Agent**: Performs password resets and profile updates.
2. **Intent Classification & Routing**: Automatically detects customer intent (or queries asking about conversation history) and routes to the correct department.
3. **RAG Pipeline**: Semantic-retrieval pipeline indexing company policy documents, pricing guides, technical manuals, and FAQs.
4. **SQLite Memory (Dual-Layer)**:
   - Custom SQLite table (`support_memory.db`) to record interactions and extract customer names to handle history questions (e.g. *"What was my previous support issue?"*).
   - LangGraph `SqliteSaver` checkpointer (`memory.db`) to persist state history across multiple turns in a thread.
5. **Human-in-the-Loop Interrupts**: Pauses graph execution for high-risk transactions:
   - Refund requests
   - Subscription cancellation
   - Account closure requests
   - Compensation requests
   - Escalation to management
6. **Supervisor Node**: Automatically reviews generated draft responses for accuracy and politeness, editing and improving them before final delivery.

---

## Project Structure

```
AI Project Submission/
│
├── knowledge_base/               # Company Knowledge Base Documents
│   ├── company_policy.txt        # Refund and cancellation policies
│   ├── pricing_guide.txt         # Subscription tiers and features
│   ├── technical_manual.txt      # Crash and troubleshooting steps
│   └── faq.txt                   # Q&A regarding account details
│
├── src/                          # Core Source Code
│   ├── __init__.py
│   ├── state.py                  # LangGraph State TypedDict
│   ├── agents.py                 # Intent classification & specialized agents
│   ├── rag.py                    # TF-IDF Cosine Similarity Retriever
│   ├── memory.py                 # SQLite customer name & conversation memory manager
│   ├── human_approval.py         # High-risk flags and interrupt routing
│   ├── supervisor.py             # Supervisor QA / response refinement agent
│   ├── graph.py                  # LangGraph setup & SqliteSaver checkpointer compilation
│   └── main.py                   # Interactive CLI for Customer/Supervisor simulation
│
├── support_memory.db             # Database for customer interactions
├── memory.db                     # Database for LangGraph state checkpoints
├── run_demo.py                   # Automation script for the 5 sample queries
├── workflow_diagram.png          # Visual LangGraph Architecture Diagram
└── README.md                     # Documentation & Setup Instructions
```

---

## SQLite Database Schemas

The system uses `support_memory.db` for custom chat history and customer profiles.

### 1. `customers` Table
Stores extracted customer details linked to their session.
```sql
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 2. `interactions` Table
Stores all user queries and system responses with department tags.
```sql
CREATE TABLE interactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    role TEXT,                      -- 'user' or 'assistant'
    content TEXT,                   -- text query/response
    intent TEXT,                    -- Sales, Technical, Billing, Account, Memory
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
```

---

## Setup & Installation

### 1. Prerequisites
Ensure you have **Python 3.10 or 3.11** installed.

### 2. Install Dependencies
Install the required packages using pip:
```bash
pip install langgraph langchain langchain-core scikit-learn numpy requests
```

### 3. API Keys (Optional)
The system checks for API keys in the environment. If keys are not set, it will run using a robust rule-based mock model that uses document analysis to generate responses, allowing you to test the entire system completely offline.
- To use **Gemini (Recommended)**:
  - Set `GOOGLE_API_KEY="your-api-key-here"`
- To use **OpenAI**:
  - Set `OPENAI_API_KEY="your-api-key-here"`
- To use **Ollama (Local)**:
  - Run Ollama with `tinyllama` loaded.
  - Set `OLLAMA_ENABLED=true` in your terminal.

---

## Run Instructions

### 1. Run Automated Demonstration Queries
To run the five sample queries (Pricing, Password Reset, App Crash, Refund with Interrupt, Memory Recall) in a single run:
```bash
python run_demo.py
```
This script will execute the workflow, print RAG documents, pause for the refund request, simulate supervisor approval, and retrieve the history for the final query.

### 2. Run Interactive CLI
To chat with the agent and act as the Human Supervisor to approve/reject/modify transactions:
```bash
python src/main.py
```
- In the CLI, you can type queries as the customer.
- When you request a refund or cancellation, the terminal will pause and ask you (as the Supervisor) to choose `approve (a)`, `reject (r)`, or `modify (m)`.
- Type `/new` to start a new chat with a fresh customer session.
