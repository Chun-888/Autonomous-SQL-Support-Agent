import sqlite3
from dotenv import load_dotenv
from google import genai
from google.genai import types
from database import DB_PATH, init_db

load_dotenv()
init_db()

client = genai.Client()

# --- 1. Define Python Tools ---

def get_order_details(order_id: str) -> dict:
    """Fetches order status, item, amount in RM, and days since delivery from the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id.upper(),)).fetchone()
    conn.close()
    if not row:
        return {"error": f"Order {order_id} not found."}
    return dict(row)

def process_refund(order_id: str, reason: str) -> dict:
    """
    Processes a refund for an order if it meets company policy:
    1. Order must exist and currently have status 'Delivered'.
    2. Must be within 7 days of delivery.
    3. Amount must be RM 500 or less.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM orders WHERE order_id = ?", (order_id.upper(),)).fetchone()
    
    if not row:
        conn.close()
        return {"approved": False, "message": f"Order {order_id} not found."}
    
    order = dict(row)
    if order["status"] != "Delivered":
        conn.close()
        return {"approved": False, "message": f"Cannot refund order with status '{order['status']}'."}
    if order["days_since_delivery"] > 7:
        conn.close()
        return {"approved": False, "message": f"Return window expired ({order['days_since_delivery']} days > 7-day policy)."}
    if order["amount_rm"] > 500.0:
        conn.close()
        return {"approved": False, "message": f"Amount RM {order['amount_rm']} exceeds RM 500 auto-refund limit."}
    
    conn.execute("UPDATE orders SET status = 'Refunded' WHERE order_id = ?", (order_id.upper(),))
    conn.commit()
    conn.close()
    return {"approved": True, "message": f"Refund of RM {order['amount_rm']} approved and processed for {order_id}. Reason: {reason}"}

def escalate_to_human(order_id: str, summary: str) -> dict:
    """Flags an order for human manager review when automated policy rules block a request."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE orders SET status = 'Escalated to Manager' WHERE order_id = ?", (order_id.upper(),))
    conn.commit()
    conn.close()
    return {"escalated": True, "message": f"Order {order_id} escalated to a human manager. Notes: {summary}"}

# --- 2. Create Stateful Chat Session ---

SYSTEM_INSTRUCTION = """
You are a helpful e-commerce customer support agent in Malaysia.
- Always check real order details using `get_order_details` before answering.
- Never approve refunds without calling `process_refund` first.
- If a refund is blocked by policy and the customer asks for human review, call `escalate_to_human`.
"""

def create_agent_session():
    return client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=[get_order_details, process_refund, escalate_to_human],
            temperature=0.1,
        ),
    )
