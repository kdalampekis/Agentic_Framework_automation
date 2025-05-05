import streamlit as st
from modules import assistant_manager, file_handler, config, chat_feedback, model_config, retrieval_config
from modules.assistant_agent import create_agent
from modules.feedback_db import init_db, save_chat_history
from modules.auth import init_auth_db, authenticate_user, register_user, get_user_by_id
import sqlite3
from dotenv import load_dotenv
from modules.event_logger import init_event_log_db
from modules.event_logger import log_event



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
                log_event(user["id"], "login", f"{user['email']} logged in")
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
    st.title("💬 Chat with Your Assistant")
    st.sidebar.selectbox("🔐 User Role", ["public", "internal", "admin"], key="user_access_level")

    # Load all necessary assistant configuration from session
    assistant_config = st.session_state.get("assistant_config", {})
    st.session_state.update(assistant_config)

    # Initialize AssistantAgent
    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
        user_id = st.session_state.get("user_id", "anonymous")
        log_event(user_id, "assistant_created",
                  f"Assistant initialized with model {st.session_state.get('gen_model_id')}")

    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        # Save user message to history DB
        save_chat_history(
            user_id=st.session_state.get("user_id", "anonymous"),
            role="user",
            message=user_input
        )

        with st.spinner("🤖 Generating response..."):
            try:
                final_answer = st.session_state.agent.query(user_input)
            except Exception as e:
                final_answer = f"⚠️ Assistant error: {str(e)}"

        st.session_state.chat_history.append({"role": "assistant", "content": final_answer})

        # Save assistant message to history DB
        save_chat_history(
            user_id=st.session_state.get("user_id", "anonymous"),
            role="assistant",
            message=final_answer
        )

        st.markdown("---")
        chat_feedback.render_feedback(question=user_input, response=final_answer)

    for msg in st.session_state.get("chat_history", []):
        st.chat_message(msg["role"]).markdown(msg["content"])

elif page == "📦 Export Assistant Bundles":
    st.title("⚙️ Platform Configurations")
    config.export_assistant_config()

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