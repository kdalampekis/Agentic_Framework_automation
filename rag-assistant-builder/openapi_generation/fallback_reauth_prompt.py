import streamlit as st
import requests

def render():
    st.subheader("🔄 Token Refresh / Re-auth Prompt")
    st.markdown("If your token has expired or is missing, provide your refresh credentials below.")

    grant_type = st.radio("Select method:", ["Refresh Token", "Manual Re-authentication"])

    if grant_type == "Refresh Token":
        client_id = st.text_input("Client ID", type="default")
        client_secret = st.text_input("Client Secret", type="password")
        refresh_token = st.text_input("Refresh Token", type="password")
        token_url = st.text_input("Token Endpoint URL")

        if st.button("🔄 Refresh Token"):
            try:
                response = requests.post(token_url, data={
                    "grant_type": "refresh_token",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token
                })
                if response.status_code == 200:
                    token_data = response.json()
                    st.success("✅ Access token retrieved successfully!")
                    st.json(token_data)
                else:
                    st.error(f"❌ Failed to refresh: {response.status_code}\n{response.text}")
            except Exception as e:
                st.error(f"❌ Error during token refresh: {e}")

    else:
        st.info("Use the OAuth fallback UI to complete manual login if no refresh token is available.")