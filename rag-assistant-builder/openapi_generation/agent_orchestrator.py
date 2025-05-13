import json
from auth_analyzer import summarize_auth_strategies
from fallback_playwright_login import run_persistent_browser, extract_auth_from_persistent
from fallback_oauth_prompt import render as render_oauth_prompt
from fallback_reauth_prompt import render as render_reauth_prompt

def analyze_auth(curl_block: str):
    curls = [c.strip() for c in curl_block.split("\n\n") if c.strip().startswith("curl")]
    strategies = summarize_auth_strategies(curls)

    for strategy in strategies:
        if strategy["auth_type"] == "Bearer" and strategy["token"]:
            return {"fallback": "none", "strategy": strategy}
        if strategy["auth_type"] == "Cookie+CSRF":
            return {"fallback": "none", "strategy": strategy}
        if strategy["likely_service"] in ["Google", "Facebook"]:
            return {"fallback": "playwright_persistent_login", "strategy": strategy}

    if any(s["auth_type"] == "Cookie" for s in strategies):
        return {"fallback": "reauth_prompt", "strategy": strategies[0]}

    return {"fallback": "oauth_prompt", "strategy": strategies[0] if strategies else {}}

def handle_auth_decision(curl_block: str):
    decision = analyze_auth(curl_block)

    if decision.get("fallback") == "none":
        print("✅ All necessary auth details are already present.")
        return decision

    if decision.get("fallback") == "playwright_persistent_login":
        print("🔁 Falling back to persistent login via Playwright...")
        run_persistent_browser()
        auth = extract_auth_from_persistent()
        return auth

    elif decision.get("fallback") == "oauth_prompt":
        print("🔁 OAuth required. Prompting user to initiate consent flow...")
        render_oauth_prompt()
        return {"fallback": "oauth_prompt_triggered"}

    elif decision.get("fallback") == "reauth_prompt":
        print("🔁 Reauthentication needed. Prompting user...")
        render_reauth_prompt()
        return {"fallback": "reauth_prompt_triggered"}

    else:
        print("❌ No valid fallback detected. Unable to proceed.")
        return {"fallback": "unhandled"}


if __name__ == "__main__":
    with open("captured_curl.txt") as f:
        curl_data = f.read()

    outcome = handle_auth_decision(curl_data)

    with open("final_auth_payload.json", "w") as f:
        json.dump(outcome, f, indent=2)

    print("\n🎯 Auth decision complete. Check final_auth_payload.json")
