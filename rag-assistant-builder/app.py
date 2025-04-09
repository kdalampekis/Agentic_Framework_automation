import streamlit as st
from modules import assistant_manager
from modules import file_handler


# ----------------------------------------
# 🌐 Streamlit App Configuration
# ----------------------------------------
st.set_page_config(
    page_title="Agent Platform",
    page_icon="🤖",
    layout="wide"
)

# ----------------------------------------
# 📌 Sidebar Navigation
# ----------------------------------------
st.sidebar.title("🧠 Agent Platform")
page = st.sidebar.radio("Navigate", [
    "🏗️ Build Assistant",
    "📁 Knowledge Base",
    "🧠 Model Settings",
    "💬 Chat Assistant",
    "⚙️ Global Settings"
])

# ----------------------------------------
# 📍 Page Router
# ----------------------------------------
if page == "🏗️ Build Assistant":
    assistant_manager.render()

elif page == "📁 Knowledge Base":
    file_handler.render()

elif page == "🧠 Model Settings":
    st.title("🧪 Model & Retrieval Configuration")
    st.info("Tune your LLM and vector search settings.")

elif page == "💬 Chat Assistant":
    st.title("💬 Chat with Your Assistant")
    st.info("Test your assistant in real-time.")

elif page == "⚙️ Global Settings":
    st.title("⚙️ Platform Configurations")
    st.info("Adjust global preferences, themes, or export settings.")
