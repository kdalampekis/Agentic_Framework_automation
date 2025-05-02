def build_prompt(user_query: str, context: str, chat_history: str = "", instructions: str = "", language: str = "English", style: str = "default", query_type: str = "fact") -> str:
    # Style-to-instruction mapping
    tone_instructions = {
        "default": "Answer accurately and clearly using the context provided.",
        "brief": "Answer briefly using bullet points. Prioritize clarity over detail.",
        "empathetic": "Provide the answer with empathy. Acknowledge any concern, then answer clearly.",
        "technical": "Provide a precise, formal, and detailed response. Use domain-specific terminology if applicable."
    }

    # Auto-map tone from query type if style is "auto"
    if style == "auto":
        if query_type == "summary":
            style = "brief"
        elif query_type == "compare":
            style = "default"
        elif query_type == "fact":
            style = "technical"
        else:
            style = "default"

    system_instructions = tone_instructions.get(style, tone_instructions["default"])

    prompt = f'''
Assistant Instructions:
{system_instructions}
{instructions}

Language: {language}

Context:
{context}

Chat History:
{chat_history}

User Question:
{user_query}

Response Rules:
- Use only the context above to answer.
- Be accurate, clear, and structured.
- If the context is insufficient, say so.
- Respond in {language}.
    '''.strip()

    return prompt