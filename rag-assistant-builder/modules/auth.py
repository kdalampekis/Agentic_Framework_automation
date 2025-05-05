import sqlite3
import bcrypt
from datetime import datetime
import os
import json


DB_PATH = "data/assistant_feedback.db"

# Ensure directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def create_user_table():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'public',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def register_user(name: str, email: str, password: str, role: str = "public") -> bool:
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                  (name, email, hash_password(password), role))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def authenticate_user(email: str, password: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, password, role FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    if user and check_password(password, user[2]):
        return {"id": user[0], "name": user[1], "role": user[3]}
    return None

def get_user_by_id(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, email, role FROM users WHERE id = ?", (user_id,))
    user = c.fetchone()
    conn.close()
    if user:
        return {"id": user[0], "name": user[1], "email": user[2], "role": user[3]}
    return None

def add_index_column_if_missing():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "vector_index" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN vector_index TEXT")
    conn.commit()
    conn.close()

def get_user_vector_index(user_id: int) -> str:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT vector_index FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def set_user_vector_index(user_id: int, index_name: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET vector_index = ? WHERE id = ?", (index_name, user_id))
    conn.commit()
    conn.close()

def add_metadata_column_if_missing():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "metadata_schema" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN metadata_schema TEXT")
    conn.commit()
    conn.close()


def set_user_metadata_schema(user_id: int, schema_fields: list):
    schema_json = json.dumps(schema_fields)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET metadata_schema = ? WHERE id = ?", (schema_json, user_id))
    conn.commit()
    conn.close()

def get_user_metadata_schema(user_id: int) -> list:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT metadata_schema FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    return json.loads(result[0]) if result and result[0] else []

def init_auth_db():
    create_user_table()
    add_index_column_if_missing()
    add_metadata_column_if_missing()


