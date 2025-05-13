import json
from auth_analyzer import analyze_auth
from fallback_playwright_login import run_persistent_login
from fallback_oauth_prompt import prompt_user_for_oauth
from fallback_reauth_prompt import prompt_user_for_reauth


def handle_auth_decision(curl_block: str):
    result = analyze_auth(curl_block)

    if result.get("fallback") == "none":
        print("✅ All necessary auth details are already present.")
        return result

    elif result.get("fallback") == "playwright_login":
        print("🔁 Fallback: Playwright Login")
        login_url = result.get("login_url") or input("Enter login URL: ")
        auth_data = run_persistent_login(login_url)
        return {"fallback": "playwright_login", "auth_data": auth_data}

    elif result.get("fallback") == "oauth":
        print("🔁 Fallback: OAuth Consent Flow")
        auth_data = prompt_user_for_oauth()
        return {"fallback": "oauth", "auth_data": auth_data}

    elif result.get("fallback") == "reauth":
        print("🔁 Fallback: Prompting for reauthentication")
        auth_data = prompt_user_for_reauth()
        return {"fallback": "reauth", "auth_data": auth_data}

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
