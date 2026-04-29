import sqlite3

DATABASE = "weather.db"

def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city TEXT NOT NULL,
                temp REAL,
                weather TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
    conn.commit()
    conn.close()