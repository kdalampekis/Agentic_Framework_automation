import sqlite3
import bcrypt
import os
import json
import base64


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


def add_config_column_if_missing():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "assistant_config" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN assistant_config TEXT")
    conn.commit()
    conn.close()


def save_assistant_config(user_id, config_dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET assistant_config = ? WHERE id = ?", (json.dumps(config_dict), user_id))
    conn.commit()
    conn.close()


def set_user_assistant_config(user_id: int, config: dict):
    """
    Stores the assistant configuration dictionary as a JSON string in the DB.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET assistant_config = ? WHERE id = ?", (json.dumps(config), user_id))
    conn.commit()
    conn.close()


def get_user_assistant_config(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT assistant_config FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    if result and result[0]:
        try:
            return json.loads(result[0])
        except json.JSONDecodeError:
            return {}
    return {}

def add_background_columns_if_missing():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "background_type" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN background_type TEXT")
    if "background_file" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN background_file TEXT")
    conn.commit()
    conn.close()

def set_user_background_file(user_id: int, file_bytes: bytes, file_type: str):
    base64_data = base64.b64encode(file_bytes).decode("utf-8")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET background_type = ?, background_file = ? WHERE id = ?", (file_type, base64_data, user_id))
    conn.commit()
    conn.close()


def get_user_background(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT background_type, background_file FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    if result and result[0] and result[1]:
        return {"type": result[0], "data": result[1]}
    return None


def add_logo_column_if_missing():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "logo_file" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN logo_file TEXT")
    conn.commit()
    conn.close()


def set_user_logo_file(user_id: int, file_bytes: bytes, file_mime_type: str):
    """
    Store the logo file (as base64) and mime type in the DB.
    """
    encoded = base64.b64encode(file_bytes).decode("utf-8")
    payload = {
        "mime_type": file_mime_type,
        "data": encoded
    }
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET logo_file = ? WHERE id = ?", (json.dumps(payload), user_id))
    conn.commit()
    conn.close()


def get_user_logo_file(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT logo_file FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    conn.close()
    if result and result[0]:
        try:
            return json.loads(result[0])
        except json.JSONDecodeError:
            return None
    return None


def add_model_and_retrieval_columns():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in c.fetchall()]
    if "retrieval_config" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN retrieval_config TEXT")
    if "model_config" not in columns:
        c.execute("ALTER TABLE users ADD COLUMN model_config TEXT")
    conn.commit()
    conn.close()


def save_model_config(user_id: int, config_dict: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET model_config = ? WHERE id = ?", (json.dumps(config_dict), user_id))
    conn.commit()
    conn.close()


def save_retrieval_config(user_id: int, config_dict: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE users SET retrieval_config = ? WHERE id = ?", (json.dumps(config_dict), user_id))
    conn.commit()
    conn.close()


def get_user_model_config(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT model_config FROM users WHERE id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row and row[0] else {}


def get_user_retrieval_config(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT retrieval_config FROM users WHERE id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row and row[0] else {}

def set_user_vector_indexes(user_id: int, index_list: list):
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("UPDATE users SET vector_indexes = ? WHERE id = ?", (json.dumps(index_list), user_id))
    conn.commit()
    conn.close()

def get_user_vector_indexes(user_id: int) -> list:
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("SELECT vector_indexes FROM users WHERE id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return json.loads(row[0]) if row and row[0] else []


def init_auth_db():
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT DEFAULT 'public',
        assistant_config TEXT,
        model_config TEXT,
        retrieval_config TEXT,
        vector_index TEXT,
        vector_indexes TEXT,  -- ✅ add this line
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()


