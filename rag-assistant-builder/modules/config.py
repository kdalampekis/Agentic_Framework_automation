import json
import streamlit as st
from pathlib import Path

def export_assistant_config():
    config = st.session_state.get("assistant_config", {})
    if not config:
        st.warning("No assistant configuration found.")
        return

    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    file_path = output_dir / "assistant_config_export.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    st.success("✅ Assistant config exported!")
    st.download_button("📥 Download Assistant Config", data=file_path.read_text(), file_name="assistant_config.json")