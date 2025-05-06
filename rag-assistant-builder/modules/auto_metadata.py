from langdetect import detect
import re
from typing import Dict

def infer_metadata(text: str) -> Dict[str, str]:
    inferred = {}

    try:
        inferred["language"] = detect(text)
    except Exception:
        inferred["language"] = "English"

    # Basic date pattern extraction (first YYYY-MM-DD or YYYY/MM/DD)
    date_match = re.search(r"(\\d{4})[-/](\\d{2})[-/](\\d{2})", text)
    if date_match:
        inferred["inferred_date"] = date_match.group(0)

    return inferred