# modules/event_logger.py
import sqlite3
from datetime import datetime
import os

LOG_DB_PATH = "data/assistant_logs.db"
os.makedirs(os.path.dirname(LOG_DB_PATH), exist_ok=True)

def init_event_log_db():
    conn = sqlite3.connect(LOG_DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS event_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            event_type TEXT,
            description TEXT,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()

def log_event(user_id: str, event_type: str, description: str):
    conn = sqlite3.connect(LOG_DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO event_logs (user_id, event_type, description, timestamp)
        VALUES (?, ?, ?, ?)
    """, (user_id, event_type, description, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def fetch_user_logs(user_id: str):
    conn = sqlite3.connect(LOG_DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM event_logs WHERE user_id = ? ORDER BY timestamp DESC", (user_id,))
    logs = c.fetchall()
    conn.close()
    return logs

