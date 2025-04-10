import streamlit as st
import time

def simulate_typing(response_text: str, delay: float = 0.02):
    output = ""
    placeholder = st.empty()
    for char in response_text:
        output += char
        placeholder.markdown(f'<div style="padding:10px; background-color:#f0f0f0; border-radius:10px;">{output}</div>', unsafe_allow_html=True)
        time.sleep(delay)
    return output