import json
from datetime import datetime
import os

FEEDBACK_LOG_PATH = os.getenv("FEEDBACK_LOG_PATH", "feedback_log.jsonl")

def log_feedback(question: str, response: str, thumb: str, comment: str = "", user_role: str = "public"):
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "question": question,
        "response": response,
        "thumb": thumb,
        "comment": comment,
        "user_role": user_role
    }

    with open(FEEDBACK_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\\n")