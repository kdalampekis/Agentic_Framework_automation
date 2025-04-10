# Define prompt_utils.py for auto-prompt generation
def build_prompt(user_query: str, context: str, chat_history: str = "", instructions: str = "", language: str = "English") -> str:
    prompt = f"""
Assistant Instructions:
{instructions}

Language: {language}

Context:
{context}

Chat History:
{chat_history}

User Question:
{user_query}

Instructions:
- Use only the context above to answer.
- Be accurate, clear, and structured.
- If the context is insufficient, say so.
- Respond in {language}.
"""
    return prompt.strip()



