import streamlit as st
from modules.feedback_logger import log_feedback
from modules.feedback_db import save_feedback_to_db, save_chat_history
from modules.event_logger import log_event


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

        user_id = st.session_state.get("user_id", "anonymous")
        user_role = st.session_state.get("user_access_level", "public")

        # Log to JSONL file (legacy logger)
        log_feedback(question, response, thumb, comment, user_role)
        log_event(user_id, "feedback_given", f"Feedback: {thumb} for Q: '{question}'")

        # Log to SQLite DB
        save_feedback_to_db(
            user_id=user_id,
            query=question,
            response=response,
            thumbs=thumb,
            comment=comment,
            metadata=user_role
        )

        # Log chat turns to history table
        save_chat_history(user_id=user_id, role="user", message=question)
        save_chat_history(user_id=user_id, role="assistant", message=response)

        st.success("✅ Feedback submitted.")
