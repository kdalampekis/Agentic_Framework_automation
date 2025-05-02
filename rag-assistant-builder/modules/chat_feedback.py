import streamlit as st
from modules.feedback_logger import log_feedback

def render_feedback(question: str, response: str):
    st.markdown("### 📝 Feedback on the Response")

    if "feedback_log" not in st.session_state:
        st.session_state.feedback_log = []

    col1, col2 = st.columns(2)
    with col1:
        up = st.button("👍", key=f"thumb_up_{question}")
    with col2:
        down = st.button("👎", key=f"thumb_down_{question}")

    comment = st.text_input("Optional Comment", key=f"feedback_comment_{question}")

    if up or down:
        thumb = "up" if up else "down"
        entry = {
            "question": question,
            "response": response,
            "thumb": thumb,
            "comment": comment
        }
        st.session_state.feedback_log.append(entry)

        # Log to file
        user_role = st.session_state.get("user_access_level", "public")
        log_feedback(question, response, thumb, comment, user_role)

        st.success("✅ Feedback submitted.")