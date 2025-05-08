import base64
import os
import streamlit as st
from dotenv import load_dotenv
from modules import (
    assistant_manager,
    file_handler,
    config,
    chat_feedback,
    model_config,
    retrieval_config,
)
from modules.es_client import get_file_from_elastic
from openapi_generation import openapi_config as openapi_module
from modules.auth import (
    init_auth_db, authenticate_user, register_user,
    get_user_metadata_schema, get_user_assistant_config
)
from modules.event_logger import init_event_log_db, log_event
from modules.feedback_db import init_db, save_chat_history
from modules.assistant_agent import create_agent
from modules.auth import get_user_logo_file, get_user_background
import sqlite3
from modules.config import default_assistant_config
from modules.file_handler import FileHandler


# --- Setup ---
st.set_page_config(page_title="Agent Platform", page_icon="🤖", layout="wide")
load_dotenv()
init_db()
init_auth_db()
init_event_log_db()

# --- Login UI ---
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
                st.session_state.assistant_config = get_user_assistant_config(user["id"])
                st.rerun()
            else:
                st.error("❌ Invalid credentials")
        else:
            success = register_user(name, email, password)
            if success:
                st.success("✅ Registered! Please log in.")
            else:
                st.error("⚠️ Email already in use.")

# --- Main Guard ---
if "user_id" not in st.session_state:
    login_ui()
    st.stop()

# --- Sidebar Navigation ---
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
    "📊 Admin Dashboard" if st.session_state.get("user_access_level") == "admin" else "",
    "🤖 Agent Platform"
])

# --- Route Handlers ---
if page == "🏗️ Build Assistant":
    assistant_manager.render()

elif page == "📁 Knowledge Base":
    file_handler.render()

elif page == "🔍 Retrieval Settings":
    retrieval_config.render()

elif page == "🧠 Model Settings":
    model_config.render()

elif page == "💬 Chat Assistant":

    user_id = st.session_state.get("user_id", "anonymous")

    config = {**default_assistant_config, **st.session_state.get("assistant_config", {})}
    for k, v in config.items():
        st.session_state[k] = v

    # Load style settings
    font_size_px = {"small": "16px", "medium": "20px", "large": "26px"}[config["font_size"]]
    line_height_val = {"compact": "1.2", "relaxed": "1.6"}[config["line_height"]]
    text_align = config.get("header_align", "center")
    font_style = config.get("font_style", "Sans-serif")
    font_color = config.get("font_color", "#ffffff")
    logo_size_px = {"small": "80", "medium": "140", "large": "200"}.get(config.get("logo_size", "medium"), "140")

    # Display logo
    logo_data = get_user_logo_file(user_id)
    if logo_data:
        st.markdown(f"<img src='data:{logo_data['mime_type']};base64,{logo_data['data']}' width='{logo_size_px}' style='display:block; margin: 0 auto;'>", unsafe_allow_html=True)

    # Display title + welcome message
    st.markdown(f"<h3 style='text-align:{text_align}; font-family:{font_style}; color:{font_color}; font-size:{font_size_px}; line-height:{line_height_val};'>{config['title']}</h3>", unsafe_allow_html=True)
    if config["welcome_message"]:
        st.markdown(f"<p style='text-align:{text_align}; font-family:{font_style}; color:{font_color}; font-size:{font_size_px}; line-height:{line_height_val};'>{config['welcome_message']}</p>", unsafe_allow_html=True)

    # Background
    if config.get("background_enabled") and config.get("background_path") == "stored_in_db":
        bg = get_user_background(user_id)
        if bg and bg["type"] == "image":
            st.markdown(f"<style>.stApp {{ background-image: url('data:image/png;base64,{bg['data']}'); background-size: cover; }}</style>", unsafe_allow_html=True)

    st.sidebar.selectbox("🔐 User Role", ["public", "internal", "admin"], key="user_access_level")

    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
        log_event(user_id, "assistant_created", f"Agent initialized with model {st.session_state.get('gen_model_id')}")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        save_chat_history(user_id=user_id, role="user", message=user_input)
        log_event(user_id, "query_submitted", user_input)

        with st.spinner("🤖 Generating response..."):
            try:
                final_answer, sources = st.session_state.agent.query(user_input)
            except Exception as e:
                final_answer = f"⚠️ Assistant error: {str(e)}"
                sources = []  # 👈 Add this

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": final_answer,
            "sources": sources  # 👈 Ensure this is passed
        })

        save_chat_history(user_id=user_id, role="assistant", message=final_answer)
        log_event(user_id, "response_generated", final_answer[:200])

    if "feedback_given" not in st.session_state:
        st.session_state.feedback_given = set()

    if st.session_state.get("preview_doc") and st.session_state.get("preview_index"):
        col1, col2 = st.columns([8, 2])
        with col1:
            st.markdown(f"### 📄 Προεπισκόπηση: {st.session_state.get('preview_filename', 'Αρχείο')}")
        with col2:
            if st.button("❌ Κλείσιμο προεπισκόπησης", key="close_preview"):
                st.session_state.preview_doc = None
                st.session_state.preview_index = None
                st.session_state.preview_filename = None
                st.rerun()

        try:
            file_content, filename = get_file_from_elastic(
                st.session_state.preview_doc,
                index=st.session_state.preview_index
            )

            # Limit preview for large files
            if len(file_content) > 2_000_000:
                st.warning("⚠️ Το αρχείο είναι πολύ μεγάλο για απευθείας προβολή. Κατεβάστε το παρακάτω.")
                FileHandler.download_file(st.session_state.preview_doc)
                st.stop()

            ext = os.path.splitext(filename)[1].lower()
            if ext == ".pdf":
                b64 = base64.b64encode(file_content).decode("utf-8")
                st.markdown(
                    f'<iframe src="data:application/pdf;base64,{b64}" width="700" height="1000"></iframe>',
                    unsafe_allow_html=True)
            elif ext in [".png", ".jpg", ".jpeg"]:
                st.image(file_content)
            elif ext == ".txt":
                st.text_area("File Content", file_content.decode("utf-8"), height=300)
            else:
                st.info("⚠️ Preview not supported for this file type.")

        except Exception as e:
            st.error(f"❌ Failed to preview file: {e}")

    for i in range(0, len(st.session_state.chat_history), 2):
        user_msg = st.session_state.chat_history[i]
        assistant_msg = st.session_state.chat_history[i + 1] if i + 1 < len(st.session_state.chat_history) else None

        if user_msg["role"] == "user":
            st.chat_message("user").markdown(user_msg["content"])

        if assistant_msg and assistant_msg["role"] == "assistant":
            font_style = st.session_state.get("font_style", "Sans-serif")
            font_color = st.session_state.get("#000000")
            st.markdown(f"""
                <div style='padding:10px; background-color: #f0f0f0; border-radius:10px; color:{font_color}; font-family:{font_style};'>
                    {assistant_msg["content"]}
                </div>
            """, unsafe_allow_html=True)

            question_key = user_msg["content"]
            if question_key not in st.session_state.feedback_given:
                with st.expander("📝 Give Feedback"):
                    submitted = chat_feedback.render_feedback(question_key, assistant_msg["content"])
                    if submitted:
                        st.session_state.feedback_given.add(question_key)


            # 🔗 Show source links
            sources = assistant_msg.get("sources", [])
            if sources:
                FileHandler.render_source_links(sources)



elif page == "🤖 Agent Platform":
    openapi_module.render()

elif page == "📦 Export Assistant Bundles":
    config.export_assistant_config()

elif page == "📊 Admin Dashboard":
    st.title("📊 Admin Dashboard")
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("SELECT id, name, email, role, created_at FROM users")
    for r in c.fetchall():
        st.write(f"👤 **{r[1]}** | 📧 {r[2]} | 🛡️ {r[3]} | 🕒 {r[4]}")
    conn.close()
