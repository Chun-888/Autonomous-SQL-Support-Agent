import sqlite3

DB_PATH = "store.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_name TEXT,
            item TEXT,
            amount_rm REAL,
            status TEXT,
            days_since_delivery INTEGER
        )
    """)
    
    # Seed sample Malaysian e-commerce orders
    sample_orders = [
        ("MY-101", "Ahmad Razak", "Mechanical Keyboard", 280.00, "Delivered", 3),
        ("MY-102", "Siti Nurhaliza", "4K Gaming Monitor", 1450.00, "Delivered", 12),
        ("MY-103", "Jason Tan", "Wireless Mouse", 120.00, "In Transit", 0),
        ("MY-104", "Priya Nair", "USB-C Hub", 85.00, "Refunded", 5),
    ]
    cursor.executemany("INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?)", sample_orders)
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized with sample orders!")
