import sqlite3
from datetime import datetime

DB_PATH = "data/assistant_feedback.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_id TEXT,
            query TEXT,
            response TEXT,
            thumbs TEXT,
            comment TEXT,
            metadata TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_id TEXT,
            role TEXT,
            message TEXT
        )
    ''')

    conn.commit()
    conn.close()


def save_feedback_to_db(user_id, query, response, thumbs, comment="", metadata=""):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO feedback (timestamp, user_id, query, response, thumbs, comment, metadata)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (datetime.utcnow().isoformat(), user_id, query, response, thumbs, comment, metadata))
    conn.commit()
    conn.close()


def save_chat_history(user_id, role, message):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO history (timestamp, user_id, role, message)
        VALUES (?, ?, ?, ?)
    """, (datetime.utcnow().isoformat(), user_id, role, message))
    conn.commit()
    conn.close()


def get_user_history(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, role, message FROM history
        WHERE user_id = ?
        ORDER BY timestamp ASC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_last_user_feedback(user_id: str):
    conn = sqlite3.connect("data/assistant_feedback.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT thumbs, comment FROM feedback
        WHERE user_id = ?
        ORDER BY timestamp DESC
        LIMIT 1
    """, (user_id,))
    row = cursor.fetchone()
    conn.close()
    return {"thumb": row[0], "comment": row[1]} if row else None
