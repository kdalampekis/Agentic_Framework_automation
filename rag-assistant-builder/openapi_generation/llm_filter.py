import os
from ibm_watsonx_ai.foundation_models import Model
from dotenv import load_dotenv

load_dotenv()

model = Model(
    model_id="meta-llama/llama-4-scout-17b-16e-instruct",
    params={
        "decoding_method": "greedy",
        "max_new_tokens": 2000
    },
    credentials={
        "apikey": os.getenv("WATSONX_API_KEY"),
        "url": os.getenv("WATSONX_URL")
    },
    project_id=os.getenv("WATSONX_PROJECT_ID")
)

def filter_relevant_curls(action_description: str, curl_block: str):
    prompt = f"""
You are an integration assistant.
The user performed this action: "{action_description}"
Here is a set of captured cURL commands from their browser during that action:

{curl_block}

Your job is to identify ONLY the cURL commands directly responsible for the main user action. Ignore unrelated requests like analytics, static files, or background sync.

Output format:
===BEGIN CURLS===
<one or more cURL commands separated by --->
===END CURLS===

===REASONING===
<brief reasoning>
"""

    try:
        result = model.generate(prompt=prompt)
        text = result["results"][0]["generated_text"]
        print("LLM RESPONSE:\n", text)  # Debug output

        if "===BEGIN CURLS===" in text and "===END CURLS===" in text:
            raw_curls = text.split("===BEGIN CURLS===")[1].split("===END CURLS===")[0].strip()
            reasoning = text.split("===REASONING===")[1].strip()

            # Split cURLs using common delimiters (--- or blank lines)
            split_curls = [c.strip() for c in raw_curls.split("---") if c.strip()]
            if not split_curls or all("curl" not in c for c in split_curls):
                # fallback if not split properly
                split_curls = [line.strip() for line in raw_curls.splitlines() if "curl" in line.strip()]
            return split_curls, reasoning

        return [], "No valid cURL section found in LLM output."

    except Exception as e:
        return [], f"Error parsing LLM response: {str(e)}"

def generate_openapi_description(curl_command: str) -> str:
    try:
        prompt = f"""Summarize what the following cURL command does in one sentence, starting with a verb:

{curl_command}
"""
        result = model.generate(prompt=prompt)
        return result["results"][0]["generated_text"].strip()
    except Exception as e:
        return f"Could not generate description: {e}"
