import streamlit as st

def render_feedback(question: str, response: str) -> bool:
    font_color = st.session_state.get("#000000")
    font_style = st.session_state.get("font_style", "Sans-serif")

    st.markdown(f"""
        <div style='padding:15px; background-color:#f0f0f0; border-radius:10px;
                    color:{font_color}; font-family:{font_style};'>
            <h3>📝 Feedback on the Response</h3>
            <p><strong>Optional Comment:</strong></p>
        </div>
    """, unsafe_allow_html=True)

    comment = st.text_input(" ", key=f"feedback_comment_{question}")

    col1, col2 = st.columns(2)
    with col1:
        up = st.button("👍", key=f"thumb_up_{question}")
    with col2:
        down = st.button("👎", key=f"thumb_down_{question}")

    if up or down:
        thumb = "up" if up else "down"
        user_id = st.session_state.get("user_id", "anonymous")
        user_role = st.session_state.get("user_access_level", "public")

        from modules.feedback_logger import log_feedback
        from modules.feedback_db import save_feedback_to_db, save_chat_history
        from modules.event_logger import log_event

        log_feedback(question, response, thumb, comment, user_role)
        log_event(user_id, "feedback_given", f"Feedback: {thumb} for Q: '{question}'")
        save_feedback_to_db(user_id, question, response, thumb, comment, user_role)
        save_chat_history(user_id, "user", question)
        save_chat_history(user_id, "assistant", response)

        st.success("✅ Feedback submitted.")
        return True
    else:
        return False
