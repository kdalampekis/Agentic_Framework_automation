# fallback_playwright_login.py
from playwright.sync_api import sync_playwright
import json
import os

PERSISTENT_PROFILE_DIR = "./browser_profiles/gmail_session"

def run_persistent_browser():
    os.makedirs(PERSISTENT_PROFILE_DIR, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=PERSISTENT_PROFILE_DIR,
            headless=False
        )
        page = browser.new_page()
        page.goto("https://mail.google.com")

        print("🔓 Please log in manually. Close the browser window when done.")
        page.wait_for_timeout(1000 * 60 * 3)  # 3-minute timeout for manual login
        browser.close()

def extract_auth_from_persistent():
    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=PERSISTENT_PROFILE_DIR,
            headless=True
        )
        page = context.pages[0] if context.pages else context.new_page()
        page.goto("https://mail.google.com")
        page.wait_for_timeout(5000)

        cookies = context.cookies()
        local_storage = page.evaluate("() => Object.assign({}, localStorage)")
        session_storage = page.evaluate("() => Object.assign({}, sessionStorage)")
        context.close()

        return {
            "source": "persistent_login",
            "cookies": cookies,
            "localStorage": local_storage,
            "sessionStorage": session_storage
        }

if __name__ == "__main__":
    run_persistent_browser()
    auth = extract_auth_from_persistent()
    with open("auth_output.json", "w") as f:
        json.dump(auth, f, indent=2)
    print("✅ Auth extracted from persistent profile.")
