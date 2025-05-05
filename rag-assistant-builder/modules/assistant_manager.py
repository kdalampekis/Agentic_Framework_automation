import streamlit as st
import streamlit.components.v1 as components
from modules.auth import (
    set_user_assistant_config,
    set_user_background_file,
    get_user_background,
    set_user_logo_file,
    get_user_logo_file
)


def update_and_persist_config(key, value):
    st.session_state.assistant_config[key] = value
    user_id = st.session_state.get("user_id")
    if user_id:
        set_user_assistant_config(user_id, st.session_state.assistant_config)


def render():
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
        "logo_size": "medium"  # options: small, medium, large
    }

    if "assistant_config" not in st.session_state:
        st.session_state.assistant_config = default_config
    else:
        for k, v in default_config.items():
            st.session_state.assistant_config.setdefault(k, v)

    st.header("🛠️ Build Your Assistant")

    # Logo Upload
    logo = st.file_uploader("Upload Logo (Optional)", type=["png", "jpg", "jpeg"])
    if logo:
        set_user_logo_file(st.session_state.user_id, logo.read(), logo.type)
        st.session_state.assistant_config["logo_path"] = "stored_in_db"
        update_and_persist_config("logo_path", "stored_in_db")
        st.success("✅ Logo uploaded!")
        logo_size = st.selectbox("Logo Size", ["small", "medium", "large"],
                                 index=["small", "medium", "large"].index(
                                     st.session_state.assistant_config.get("logo_size", "medium")
                                 ),
                                 key="logo_size_select",
                                 on_change=lambda: update_and_persist_config("logo_size",
                                                                             st.session_state.logo_size_select)
                                 )

    # Header alignment
    align = st.selectbox("Header Alignment", ["left", "center", "right"],
                         index=["left", "center", "right"].index(
                             st.session_state.assistant_config.get("header_align", "left")),
                         key="header_align_select",
                         on_change=lambda: update_and_persist_config("header_align",
                                                                     st.session_state.header_align_select))

    # Title
    st.text_input("Assistant Title", value=st.session_state.assistant_config["title"],
                  key="title_input", on_change=lambda: update_and_persist_config("title", st.session_state.title_input))

    # Welcome Message
    st.text_area("Welcome Message", value=st.session_state.assistant_config["welcome_message"],
                 key="welcome_input",
                 on_change=lambda: update_and_persist_config("welcome_message", st.session_state.welcome_input))

    # Instructions
    st.text_area("Assistant Instructions (e.g., tone, language, personality)",
                 value=st.session_state.assistant_config["instructions"],
                 key="instructions_input",
                 on_change=lambda: update_and_persist_config("instructions", st.session_state.instructions_input))

    # Font Style
    st.selectbox("Font Style", ["Sans-serif", "Sans", "Serif", "Monospace"],
                 index=["Sans-serif", "Serif","Sans", "Monospace"].index(
                     st.session_state.assistant_config.get("font_style", "Sans-serif")),
                 key="font_style_select",
                 on_change=lambda: update_and_persist_config("font_style", st.session_state.font_style_select))

    # Font Size
    st.selectbox("Font Size", ["small", "medium", "large"],
                 index=["small", "medium", "large"].index(
                     st.session_state.assistant_config.get("font_size", "medium")),
                 key="font_size_select",
                 on_change=lambda: update_and_persist_config("font_size", st.session_state.font_size_select))

    # Line Height
    st.selectbox("Line Height", ["compact", "relaxed"],
                 index=["compact", "relaxed"].index(
                     st.session_state.assistant_config.get("line_height", "relaxed")),
                 key="line_height_select",
                 on_change=lambda: update_and_persist_config("line_height", st.session_state.line_height_select))

    # Theme Mode
    st.radio("Theme Mode", ["light", "dark"],
             index=["light", "dark"].index(st.session_state.assistant_config.get("theme_mode", "dark")),
             key="theme_mode_toggle",
             on_change=lambda: update_and_persist_config("theme_mode", st.session_state.theme_mode_toggle))

    # Primary Color
    st.color_picker("Primary Color", st.session_state.assistant_config.get("primary_color", "#4CAF50"),
                    key="primary_color_picker",
                    on_change=lambda: update_and_persist_config("primary_color", st.session_state.primary_color_picker))

    # Secondary Color
    st.color_picker("Secondary Color", st.session_state.assistant_config.get("secondary_color", "#2196F3"),
                    key="secondary_color_picker",
                    on_change=lambda: update_and_persist_config("secondary_color",
                                                                st.session_state.secondary_color_picker))

    # Font Color
    st.color_picker("Font Color", st.session_state.assistant_config.get("font_color", "#ffffff"),
                    key="font_color_picker",
                    on_change=lambda: update_and_persist_config("font_color", st.session_state.font_color_picker))

    # Background Toggle
    st.checkbox("Enable Background",
                value=st.session_state.assistant_config.get("background_enabled", True),
                key="background_enabled_toggle",
                on_change=lambda: update_and_persist_config("background_enabled",
                                                            st.session_state.background_enabled_toggle))

    # Background Type
    bg_type = st.selectbox("Background Type", ["Image", "Video", "HTML"],
                           index=["Image", "Video", "HTML"].index(
                               st.session_state.assistant_config.get("background_type") or "Image"),
                           key="background_type_select",
                           on_change=lambda: update_and_persist_config("background_type",
                                                                       st.session_state.background_type_select))

    st.session_state.assistant_config["background_type"] = bg_type

    # Upload Background File
    if bg_type == "Image":
        uploaded = st.file_uploader("Upload Background Image (JPG/PNG)", type=["jpg", "jpeg", "png"])
    elif bg_type == "Video":
        uploaded = st.file_uploader("Upload Background Video (MP4/WEBM)", type=["mp4", "webm"])
    else:
        uploaded = st.file_uploader("Upload HTML File", type=["html"])

    if uploaded:
        set_user_background_file(
            user_id=st.session_state.user_id,
            file_bytes=uploaded.read(),
            file_type=bg_type.lower()
        )
        st.session_state.assistant_config["background_path"] = "stored_in_db"
        update_and_persist_config("background_path", "stored_in_db")
        st.success(f"✅ {bg_type} uploaded and stored successfully!")

    # -------------------------
    # 🔍 Live Preview
    # -------------------------
    st.markdown("---")
    st.subheader("🔍 Live Preview")

    # Header Alignment

    font_color = st.session_state.assistant_config.get("font_color", "#ffffff")
    font_style = st.session_state.assistant_config.get("font_style", "Sans-serif")
    font_size = {
        "small": "16px",
        "medium": "20px",
        "large": "26px"
    }[st.session_state.assistant_config.get("font_size", "medium")]

    line_height = {
        "compact": "1.2",
        "relaxed": "1.6"
    }[st.session_state.assistant_config.get("line_height", "relaxed")]



    # Load and show logo if available
    logo_size_px = {
        "small": "80",
        "medium": "140",
        "large": "200"
    }[st.session_state.assistant_config.get("logo_size", "medium")]

    logo_data = get_user_logo_file(st.session_state.user_id)
    if logo_data:
        st.markdown(
            f"<div style='text-align:{align}; margin-bottom: 10px;'>"
            f"<img src='data:{logo_data['mime_type']};base64,{logo_data['data']}' width='{logo_size_px}'>"
            f"</div>",
            unsafe_allow_html=True
        )

    st.markdown(
        f"<div style='text-align:{align}; color:{font_color}; font-family:{font_style}; "
        f"font-size:{font_size}; line-height:{line_height};'>"
        f"<h3>{st.session_state.assistant_config['title']}</h3>"
        f"<p>{st.session_state.assistant_config['welcome_message']}</p>"
        f"<em>Prompt Instructions: {st.session_state.assistant_config['instructions']}</em>"
        f"</div>",
        unsafe_allow_html=True
    )

    if st.session_state.assistant_config.get("background_enabled", True):
        bg_data = get_user_background(st.session_state.user_id)
        if bg_data:
            if bg_data["type"] == "image":
                st.image(f"data:image/png;base64,{bg_data['data']}", use_container_width=True)
            elif bg_data["type"] == "video":
                st.video(f"data:video/mp4;base64,{bg_data['data']}")
            elif bg_data["type"] == "html":
                components.html(bg_data["data"], height=500, scrolling=True)

    # Flatten config into session_state keys
    for key, value in st.session_state.assistant_config.items():
        st.session_state[key] = value
