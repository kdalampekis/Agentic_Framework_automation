from playwright.sync_api import sync_playwright
import json
import os

# Define path where Playwright will store the user data (cookies, local storage, etc.)
USER_DATA_DIR = "persistent_google_profile"
OUTPUT_FILE = "auth_output.json"

def perform_login_with_persistence():
    with sync_playwright() as p:
        # Use persistent context to store login state
        browser = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            headless=False  # Set to True if you don't want to open the browser
        )

        page = browser.new_page()

        # Go to Gmail (or any Google page, login will be reused if session exists)
        page.goto("https://mail.google.com/")

        # Optional: Wait for Gmail inbox to load
        try:
            page.wait_for_selector('div[role="main"]', timeout=15000)
            print("✅ Gmail loaded successfully.")
        except Exception:
            print("⚠️ Gmail did not load fully — maybe login is still required.")

        # Extract authentication data
        cookies = browser.cookies()
        local_storage = page.evaluate("() => Object.assign({}, window.localStorage)")
        session_storage = page.evaluate("() => Object.assign({}, window.sessionStorage)")

        # Save to file
        with open(OUTPUT_FILE, "w") as f:
            json.dump({
                "cookies": cookies,
                "localStorage": local_storage,
                "sessionStorage": session_storage
            }, f, indent=2)

        print(f"✅ Auth data saved to: {OUTPUT_FILE}")
        browser.close()


if __name__ == "__main__":
    if not os.path.exists(USER_DATA_DIR):
        print("🔐 First-time login required. A browser will open. Please log in to Gmail manually.")
    else:
        print("🔁 Reusing saved login session.")
    perform_login_with_persistence()
