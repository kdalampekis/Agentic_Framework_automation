import os
import sqlite3
import streamlit as st
from dotenv import load_dotenv
from modules import assistant_manager, file_handler, config, chat_feedback, model_config, retrieval_config
from modules.assistant_agent import create_agent
from modules.feedback_db import init_db, save_chat_history
from modules.auth import (
    init_auth_db, authenticate_user, register_user,
    get_user_by_id, get_user_metadata_schema, set_user_metadata_schema
)
from modules.event_logger import init_event_log_db, log_event

# ----------------------------------------
# 🌐 Streamlit App Configuration
# ----------------------------------------
st.set_page_config(
    page_title="Agent Platform",
    page_icon="🤖",
    layout="wide"
)

# ----------------------------------------
# 🔐 Load .env secrets
# ----------------------------------------
load_dotenv()

# ----------------------------------------
# 🧠 Initialize Databases
# ----------------------------------------
init_db()
init_auth_db()
init_event_log_db()

# ----------------------------------------
# 🔐 Login or Sign-up UI
# ----------------------------------------
def login_ui():
    st.title("🔐 Login to Your Assistant")
    choice = st.radio("Have an account?", ["Login", "Sign Up"])

    with st.form("auth_form"):
        name = st.text_input("Name", key="name") if choice == "Sign Up" else ""
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Submit")

    if submitted:
        if choice == "Login":
            user = authenticate_user(email, password)
            if user:
                st.session_state.user_id = user["id"]
                st.session_state.user_name = user["name"]
                st.session_state.user_access_level = user["role"]
                st.session_state.schema_fields = get_user_metadata_schema(user["id"])
                log_event(user["id"], "login", "User logged in")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")
        else:
            success = register_user(name, email, password)
            if success:
                st.success("✅ Registered! Please log in.")
            else:
                st.error("⚠️ Email already in use.")

# ----------------------------------------
# 🔒 Require login before app loads
# ----------------------------------------
if "user_id" not in st.session_state:
    login_ui()
    st.stop()

# ----------------------------------------
# 📌 Sidebar Navigation
# ----------------------------------------
st.sidebar.title(f"🧠 Agent Platform | {st.session_state.get('user_name')}")
if st.sidebar.button("🚪 Logout"):
    log_event(st.session_state.get("user_id", "anonymous"), "logout", "User logged out")
    st.session_state.clear()
    st.rerun()

page = st.sidebar.radio("Navigate", [
    "🏗️ Build Assistant",
    "📁 Knowledge Base",
    "🔍 Retrieval Settings",
    "🧠 Model Settings",
    "💬 Chat Assistant",
    "📦 Export Assistant Bundles",
    "📊 Admin Dashboard" if st.session_state.get("user_access_level") == "admin" else ""
])

# ----------------------------------------
# 📍 Page Router
# ----------------------------------------
if page == "🏗️ Build Assistant":
    assistant_manager.render()

elif page == "📁 Knowledge Base":
    file_handler.render()

elif page == "🔍 Retrieval Settings":
    retrieval_config.render()

elif page == "🧠 Model Settings":
    model_config.render()

elif page == "💬 Chat Assistant":
    assistant_config = st.session_state.get("assistant_config", {})
    st.session_state.update(assistant_config)

    # Render assistant title and intro
    st.markdown(f"## 🤖 {assistant_config.get('assistant_title', 'Chat with Your Assistant')}")
    intro = assistant_config.get("assistant_intro", "")
    if intro:
        st.markdown(f"> {intro}")

    # Inject dynamic background with adaptive styling
    background_url = assistant_config.get("background_url")
    background_type = assistant_config.get("background_type", "image")  # default = image

    if background_url:
        if background_type == "image":
            st.markdown(
                f"""
                <style>
                .stApp {{
                    background-image: linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)), url('{background_url}');
                    background-size: cover;
                    background-repeat: no-repeat;
                    background-attachment: fixed;
                    color: white !important;
                }}
                .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown p {{
                    color: white !important;
                }}
                </style>
                """,
                unsafe_allow_html=True
            )

        elif background_type == "video":
            st.markdown(
                f"""
                <style>
                .stApp {{
                    background: black;
                    color: white !important;
                }}
                .background-video {{
                    position: fixed;
                    right: 0;
                    bottom: 0;
                    min-width: 100%;
                    min-height: 100%;
                    z-index: -1;
                    opacity: 0.6;
                }}
                </style>
                <video autoplay muted loop class="background-video">
                    <source src="{background_url}" type="video/mp4">
                </video>
                """,
                unsafe_allow_html=True
            )

        elif background_type == "html":
            try:
                with open(background_url, "r", encoding="utf-8") as f:
                    html_content = f.read()
                st.components.v1.html(html_content, height=800)
            except Exception as e:
                st.error(f"⚠️ Error loading HTML background: {e}")

    st.sidebar.selectbox("🔐 User Role", ["public", "internal", "admin"], key="user_access_level")

    # 👇 Ensure assistant_config values are accessible as session_state keys
    assistant_config = st.session_state.get("assistant_config", {})
    for k, v in assistant_config.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Initialize AssistantAgent
    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
        user_id = st.session_state.get("user_id", "anonymous")
        log_event(user_id, "assistant_created", f"Assistant initialized with model {st.session_state.get('gen_model_id')}")

    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        save_chat_history(user_id=st.session_state.get("user_id", "anonymous"), role="user", message=user_input)
        log_event(st.session_state.get("user_id", "anonymous"), "query_submitted", user_input)

        with st.spinner("🤖 Generating response..."):
            try:
                final_answer = st.session_state.agent.query(user_input)
            except Exception as e:
                final_answer = f"⚠️ Assistant error: {str(e)}"

        st.session_state.chat_history.append({"role": "assistant", "content": final_answer})
        save_chat_history(user_id=st.session_state.get("user_id", "anonymous"), role="assistant", message=final_answer)
        log_event(st.session_state.get("user_id", "anonymous"), "response_generated", final_answer[:200])

        st.markdown("---")
        chat_feedback.render_feedback(question=user_input, response=final_answer)

    for msg in st.session_state.get("chat_history", []):
        st.chat_message(msg["role"]).markdown(msg["content"])


elif page == "📦 Export Assistant Bundles":
    st.title("⚙️ Platform Configurations")
    config.export_assistant_config()
    log_event(st.session_state.get("user_id", "anonymous"), "config_exported", "User exported assistant configuration")

elif page == "📊 Admin Dashboard":
    st.title("📊 Admin Dashboard")
    st.markdown("#### Registered Users")
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("SELECT id, name, email, role, created_at FROM users")
    rows = c.fetchall()
    conn.close()

    for r in rows:
        st.write(f"👤 **{r[1]}** | 📧 {r[2]} | 🛡️ {r[3]} | 🕒 {r[4]}")
