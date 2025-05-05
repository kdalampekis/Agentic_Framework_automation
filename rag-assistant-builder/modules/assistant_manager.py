from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components


def render():
    if "assistant_config" not in st.session_state:
        st.session_state.assistant_config = {
            "title": "My Assistant",
            "welcome_message": "Hello! How can I help you today?",
            "instructions": "",
            "background_type": None,
            "background_path": None
        }

    st.header("🛠️ Build Your Assistant")

    # Title
    st.text_input("Assistant Title", value=st.session_state.assistant_config["title"],
                  key="title_input", on_change=lambda: st.session_state.assistant_config.update(
                      {"title": st.session_state.title_input}
                  ))

    # Welcome Message
    st.text_area("Welcome Message", value=st.session_state.assistant_config["welcome_message"],
                 key="welcome_input", on_change=lambda: st.session_state.assistant_config.update(
                     {"welcome_message": st.session_state.welcome_input}
                 ))

    # Instructions (Prompt Behavior)
    st.text_area("Assistant Instructions (e.g., tone, language, personality)",
                 value=st.session_state.assistant_config["instructions"],
                 key="instructions_input", on_change=lambda: st.session_state.assistant_config.update(
                     {"instructions": st.session_state.instructions_input}
                 ))

    # Background Type Selection
    bg_type = st.selectbox("Background Type", ["Image", "Video", "HTML"])
    st.session_state.assistant_config["background_type"] = bg_type

    # Upload File
    if bg_type == "Image":
        uploaded = st.file_uploader("Upload Background Image (JPG/PNG)", type=["jpg", "jpeg", "png"])
    elif bg_type == "Video":
        uploaded = st.file_uploader("Upload Background Video (MP4/WEBM)", type=["mp4", "webm"])
    else:
        uploaded = st.file_uploader("Upload HTML File", type=["html"])

    if uploaded:
        assets_dir = Path(__file__).resolve().parent.parent / "assets"
        assets_dir.mkdir(exist_ok=True)
        file_path = assets_dir / uploaded.name
        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())
        st.session_state.assistant_config["background_path"] = str(file_path.relative_to(Path.cwd()))
        st.success(f"✅ {bg_type} uploaded successfully!")

    # Preview
    st.markdown("---")
    st.subheader("🔍 Preview")
    st.markdown(f"### {st.session_state.assistant_config['title']}")
    st.markdown(f"{st.session_state.assistant_config['welcome_message']}")
    st.markdown(f"*Prompt Instructions:* _{st.session_state.assistant_config['instructions']}_")

    bg_path = st.session_state.assistant_config.get("background_path")
    if bg_path:
        bg_type = st.session_state.assistant_config["background_type"]
        if bg_type == "Image":
            st.image(bg_path, use_container_width=True)
        elif bg_type == "Video":
            st.video(bg_path)
        elif bg_type == "HTML":
            with open(bg_path, "r", encoding="utf-8") as f:
                html = f.read()
                st.components.v1.html(html, height=500, scrolling=True)
