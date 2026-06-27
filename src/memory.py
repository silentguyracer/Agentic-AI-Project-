import sqlite3
import re
import os

DB_FILE = "support_memory.db"

def db_init():
    """Initializes the SQLite database tables."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Table to store customer profiles (like name)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id TEXT PRIMARY KEY,
        customer_name TEXT,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Table to store conversation history
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS interactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT,
        role TEXT,
        content TEXT,
        intent TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
    )
    """)
    
    conn.commit()
    conn.close()

def save_customer_name(customer_id, name):
    """Saves or updates a customer's name."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO customers (customer_id, customer_name, updated_at)
    VALUES (?, ?, CURRENT_TIMESTAMP)
    ON CONFLICT(customer_id) DO UPDATE SET
        customer_name = excluded.customer_name,
        updated_at = CURRENT_TIMESTAMP
    """, (customer_id, name))
    conn.commit()
    conn.close()

def get_customer_name(customer_id):
    """Retrieves a customer's name by ID."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT customer_name FROM customers WHERE customer_id = ?", (customer_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def save_interaction(customer_id, role, content, intent=None):
    """Saves an interaction (user query or assistant response) to the database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Try to extract customer name if the user mentions it
    if role == "user":
        name = extract_name(content)
        if name:
            save_customer_name(customer_id, name)
            
    cursor.execute("""
    INSERT INTO interactions (customer_id, role, content, intent, timestamp)
    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (customer_id, role, content, intent))
    conn.commit()
    conn.close()

def get_history(customer_id, limit=20):
    """Gets the conversation history for a specific customer."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT role, content FROM interactions 
    WHERE customer_id = ? 
    ORDER BY timestamp ASC 
    LIMIT ?
    """, (customer_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r, "content": c} for r, c in rows]

def get_previous_issues(customer_id):
    """Retrieves the previous user queries (ignoring memory recall queries) to resolve history questions."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    # Find all user messages, excluding memory queries
    cursor.execute("""
    SELECT content, intent, timestamp FROM interactions 
    WHERE customer_id = ? AND role = 'user' AND (intent IS NULL OR intent != 'Memory')
    ORDER BY timestamp DESC
    """, (customer_id,))
    rows = cursor.fetchall()
    conn.close()
    return [{"query": r[0], "intent": r[1], "timestamp": r[2]} for r in rows]

def extract_name(text):
    """Helper to extract names from common patterns (e.g. My name is David)."""
    patterns = [
        r"(?i)\bmy name is\s+([A-Za-z]+)",
        r"(?i)\bi am\s+([A-Za-z]+)",
        r"(?i)\bi'm\s+([A-Za-z]+)"
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()
    return None

# Auto-initialize on import
db_init()
