import streamlit as st
from modules import assistant_manager, file_handler, config, chat_feedback, model_config
from modules.utils import simulate_typing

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
    model_config.render()

elif page == "💬 Chat Assistant":
    st.title("💬 Chat with Your Assistant")

    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        # Fake streaming response for now
        response = f"🔮 Response to: {user_input}"
        final = simulate_typing(response)
        st.session_state.chat_history.append({"role": "assistant", "content": final})

        # Show feedback UI
        st.markdown("---")
        chat_feedback.render_feedback(question=user_input, response=final)

    # Display previous messages
    for msg in st.session_state.get("chat_history", []):
        if msg["role"] == "user":
            st.chat_message("user").markdown(msg["content"])
        else:
            st.chat_message("assistant").markdown(msg["content"])

elif page == "⚙️ Global Settings":
    st.title("⚙️ Platform Configurations")
    config.export_assistant_config()
