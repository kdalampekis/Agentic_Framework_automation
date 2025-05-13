# ✅ Final version of auth_analyzer.py
import re
from typing import List, Dict, Optional

def extract_header(curl: str, header_name: str) -> Optional[str]:
    pattern = re.compile(rf'-H\s+"{header_name}:\s*([^"\r\n]+)"', re.IGNORECASE)
    match = pattern.search(curl)
    return match.group(1) if match else None

def extract_token(curl: str) -> Optional[str]:
    auth = extract_header(curl, "Authorization")
    if auth and "Bearer" in auth:
        return auth.split("Bearer")[-1].strip()
    return None

def detect_csrf(curl: str) -> Optional[str]:
    token = extract_header(curl, "X-CSRF-Token") or extract_header(curl, "X-Framework-Xsrf-Token")
    return token

def extract_cookies(curl: str) -> Optional[str]:
    return extract_header(curl, "Cookie")

def is_google_or_facebook(url: str) -> Optional[str]:
    if "google.com" in url:
        return "Google"
    if "facebook.com" in url:
        return "Facebook"
    return None

def summarize_auth_strategies(curls: List[str]) -> List[Dict]:
    results = []
    for curl in curls:
        url_match = re.search(r'curl\s+-X\s+\w+\s+"([^"]+)"', curl)
        url = url_match.group(1) if url_match else ""

        token = extract_token(curl)
        csrf = detect_csrf(curl)
        cookie = extract_cookies(curl)
        service = is_google_or_facebook(url)

        auth_type = "Bearer" if token else ("Cookie+CSRF" if cookie and csrf else ("Cookie" if cookie else "None"))
        replayable = bool(token or cookie)

        results.append({
            "url": url,
            "auth_type": auth_type,
            "token": token,
            "csrf": csrf,
            "cookies": cookie,
            "likely_service": service,
            "replayable": replayable
        })
    return results
