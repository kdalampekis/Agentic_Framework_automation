import sqlite3
import streamlit as st
from dotenv import load_dotenv
from modules import assistant_manager, file_handler, config, chat_feedback, model_config, retrieval_config
from modules.assistant_agent import create_agent
from modules.feedback_db import init_db, save_chat_history
from modules.auth import (
    init_auth_db, authenticate_user, register_user,
    get_user_metadata_schema
)
from modules.event_logger import init_event_log_db, log_event
from modules.auth import get_user_assistant_config  # make sure it's imported at the top
from modules.auth import get_user_model_config, get_user_retrieval_config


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

                # Load assistant config into session
                from modules.auth import get_user_assistant_config
                st.session_state.assistant_config = get_user_assistant_config(user["id"])

                # Flatten keys for global use
                st.session_state["assistant_title"] = st.session_state.assistant_config.get("assistant_title",
                                                                                            "My Assistant")
                st.session_state["assistant_intro"] = st.session_state.assistant_config.get("assistant_intro", "")
                st.session_state["instructions"] = st.session_state.assistant_config.get("instructions", "")
                st.session_state["background_type"] = st.session_state.assistant_config.get("background_type")
                st.session_state["background_url"] = st.session_state.assistant_config.get("background_url")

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
    user_id = st.session_state.get("user_id", "anonymous")

    # ---- Fetch Assistant Config from DB ----
    db_config = get_user_assistant_config(user_id) or {}
    default_config = {
        "title": "My Assistant",
        "welcome_message": "Hello! How can I help you today?",
        "instructions": "",
        "background_type": None,
        "background_path": None,
        "background_enabled": True,
        "font_color": "#ffffff",
        "font_style": "Sans-serif",
        "font_size": "medium",
        "line_height": "relaxed",
        "theme_mode": "dark",
        "primary_color": "#4CAF50",
        "secondary_color": "#2196F3",
        "header_align": "left",
        "logo_path": None,
        "logo_size": "medium"
    }
    config = {**default_config, **db_config}
    st.session_state.assistant_config = config

    # Flatten values for easy use
    for key, value in config.items():
        st.session_state[key] = value

    if "retrieval_config" not in st.session_state:
        st.session_state.retrieval_config = get_user_retrieval_config(user_id) or {}

    model_config = get_user_model_config(user_id) or {}
    for k, v in model_config.items():
        st.session_state[k] = v

    # ---- Compute Styles ----
    font_size_px = {"small": "16px", "medium": "20px", "large": "26px"}[config["font_size"]]
    line_height_val = {"compact": "1.2", "relaxed": "1.6"}[config["line_height"]]
    text_align = config.get("header_align", "left")
    font_style = config.get("font_style", "Sans-serif")
    font_color = config.get("font_color", "#ffffff")

    # Logo Size
    logo_size_px = {"small": "80", "medium": "140", "large": "200"}.get(config.get("logo_size", "medium"), "140")

    # ---- Render Branding Header ----
    st.markdown(f"<div style='text-align:{text_align}; font-family:{font_style}; color:{font_color}; "
                f"font-size:{font_size_px}; line-height:{line_height_val};'>",
                unsafe_allow_html=True)

    # ---- Render Logo ----
    from modules.auth import get_user_logo_file
    logo_data = get_user_logo_file(user_id)
    if logo_data:
        st.markdown(
            f"<img src='data:{logo_data['mime_type']};base64,{logo_data['data']}' "
            f"width='{logo_size_px}' style='display:block; margin: 0 auto;'>",
            unsafe_allow_html=True
        )

    # Title & Welcome Message with proper alignment per element
    st.markdown(
        f"<h3 style='text-align:{text_align}; font-family:{font_style}; "
        f"color:{font_color}; font-size:{font_size_px}; line-height:{line_height_val};'>"
        f"{config['title']}</h3>",
        unsafe_allow_html=True
    )

    if config["welcome_message"]:
        st.markdown(
            f"<p style='text-align:{text_align}; font-family:{font_style}; "
            f"color:{font_color}; font-size:{font_size_px}; line-height:{line_height_val};'>"
            f"{config['welcome_message']}</p>",
            unsafe_allow_html=True
        )

    if config["instructions"]:
        st.markdown(
            f"<em style='text-align:{text_align}; display: block; font-family:{font_style}; "
            f"color:{font_color}; font-size:{font_size_px}; line-height:{line_height_val};'>"
            f"Prompt Instructions: {config['instructions']}</em>",
            unsafe_allow_html=True
        )
    # ---- Dynamic Background ----
    if config.get("background_enabled") and config.get("background_path") == "stored_in_db":
        from modules.auth import get_user_background
        bg = get_user_background(user_id)
        if bg:
            if bg["type"] == "image":
                st.markdown(f"""
                    <style>
                    .stApp {{
                        background-image: linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0.5)), url("data:image/png;base64,{bg['data']}");
                        background-size: cover;
                        background-repeat: no-repeat;
                        background-attachment: fixed;
                        color: {font_color};
                        font-family: {font_style};
                    }}
                    </style>
                """, unsafe_allow_html=True)
            elif bg["type"] == "video":
                st.markdown(f"""
                    <style>
                    .stApp {{
                        background: black;
                        color: {font_color};
                        font-family: {font_style};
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
                        <source src="data:video/mp4;base64,{bg['data']}" type="video/mp4">
                    </video>
                """, unsafe_allow_html=True)
            elif bg["type"] == "html":
                import base64
                try:
                    decoded_html = base64.b64decode(bg["data"]).decode("utf-8")
                    st.components.v1.html(decoded_html, height=800)
                except Exception as e:
                    st.error(f"⚠️ Failed to render HTML background: {e}")

    # ---- Role Selector & Agent Init ----
    st.sidebar.selectbox("🔐 User Role", ["public", "internal", "admin"], key="user_access_level")

    if "agent" not in st.session_state:
        st.session_state.agent = create_agent()
        log_event(user_id, "assistant_created",
                  f"Assistant initialized with model {st.session_state.get('gen_model_id')}")

    # ---- Chat Interaction ----
    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        save_chat_history(user_id=user_id, role="user", message=user_input)
        log_event(user_id, "query_submitted", user_input)

        with st.spinner("🤖 Generating response..."):
            try:
                final_answer = st.session_state.agent.query(user_input)
            except Exception as e:
                final_answer = f"⚠️ Assistant error: {str(e)}"

        st.session_state.chat_history.append({"role": "assistant", "content": final_answer})
        save_chat_history(user_id=user_id, role="assistant", message=final_answer)
        log_event(user_id, "response_generated", final_answer[:200])
        st.markdown("---")
        chat_feedback.render_feedback(question=user_input, response=final_answer)

    # ---- Chat History ----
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
