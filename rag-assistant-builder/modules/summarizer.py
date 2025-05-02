import requests
import os

# Placeholder — these should be moved to a .env file later
WATSONX_SUMMARIZER_URL = os.getenv("WATSONX_SUMMARIZER_URL", "https://your-watsonx-endpoint.com/summarize")
WATSONX_API_KEY = os.getenv("WATSONX_API_KEY", "your-api-key")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "your-project-id")

def summarize_text(text: str, max_tokens: int = 100) -> str:
    if not text or len(text.strip()) < 20:
        return "Too short to summarize."

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {WATSONX_API_KEY}",
        "Project-ID": WATSONX_PROJECT_ID
    }

    payload = {
        "input": text,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens": max_tokens,
            "repetition_penalty": 1.2
        }
    }

    try:
        response = requests.post(WATSONX_SUMMARIZER_URL, headers=headers, json=payload)
        response.raise_for_status()
        summary = response.json()["results"][0]["generated_text"]
        return summary.strip()
    except Exception as e:
        return f"[Summary Error: {str(e)}]"