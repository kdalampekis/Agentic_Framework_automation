import streamlit as st
from langdetect import detect
from modules.feedback_db import get_last_user_feedback


def build_prompt(
    user_query: str,
    context: str,
    chat_history: str = "",
    instructions: str = "",
    style: str = "default",
    query_type: str = "fact"
) -> str:
    # Style-based tone instruction
    tone_instructions = {
        "default": "Answer clearly and accurately using the provided context.",
        "brief": "Give a concise response using bullet points where possible.",
        "empathetic": "Respond with empathy. Acknowledge the user's concerns before answering.",
        "technical": "Respond with technical precision. Use relevant terminology when appropriate."
    }

    # Map auto-style to inferred type
    if style == "auto":
        if query_type == "summary":
            style = "brief"
        elif query_type == "compare":
            style = "default"
        elif query_type == "fact":
            style = "technical"
        else:
            style = "default"

    tone = tone_instructions.get(style, tone_instructions["default"])

    # 🔍 Detect language if not set
    language = detect(user_query)


    # Few-shot QnA examples
    examples = st.session_state.get("qna_examples", "").strip()
    example_block = f"Few-shot Examples:\n{examples}\n\n" if examples else ""

    # Ensure context is not empty (retrieved info)
    if not context.strip():
        context = "No relevant information was found in the knowledge base."

    user_id = st.session_state.get("user_id", "anonymous")
    feedback = get_last_user_feedback(user_id)
    feedback_block = ""
    if feedback:
        thumb = "👍" if feedback["thumb"] == "up" else "👎"
        comment = feedback["comment"]
        feedback_block = f"\n\nUser's Last Feedback:\n- Thumb: {thumb}\n- Comment: {comment}"

    # 🧠 Build prompt
    prompt = f"""
Assistant Instructions:
{tone}
{instructions}

Language: {language}

{example_block}

User's Last Feedback:
{feedback_block}

Context:
{context}

Chat History:
{chat_history}

User Question:
{user_query}


Response Rules:
- Only use the context above to answer.
- Respond in {language}.
- If context is insufficient, say so.
- Format response clearly and helpfully.
""".strip()

    return prompt
