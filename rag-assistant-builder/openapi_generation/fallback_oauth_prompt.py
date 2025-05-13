import streamlit as st


def render():
    st.title("🔐 OAuth Flow Required")

    st.markdown("""
    The system has detected that the API you're trying to access requires an **OAuth 2.0 flow** for authentication.

    This means the application must:
    - Redirect the user to an authorization URL
    - Obtain a temporary authorization code
    - Exchange it for an access token (and optionally, a refresh token)

    ---

    #### 📋 Please provide the following OAuth details:
    """)

    client_id = st.text_input("Client ID")
    client_secret = st.text_input("Client Secret", type="password")
    auth_url = st.text_input("Authorization URL")
    token_url = st.text_input("Token URL")
    redirect_uri = st.text_input("Redirect URI", value="http://localhost:8000/callback")
    scope = st.text_input("Scopes (comma separated)", value="email,profile")

    if st.button("🚀 Generate Authorization Link"):
        if not all([client_id, auth_url, redirect_uri]):
            st.warning("Please fill in the required fields.")
            return

        full_url = f"{auth_url}?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}&scope={scope.replace(' ', '').replace(',', '%20')}"
        st.success("✅ Open the link below to complete OAuth authorization:")
        st.markdown(f"[🔗 Click to Authorize]({full_url})")

        st.info("Once you receive the authorization code, paste it below to exchange for tokens.")

        auth_code = st.text_input("Authorization Code")
        if st.button("🎟️ Exchange for Access Token") and auth_code:
            st.warning(
                "🔄 Token exchange step not implemented in UI yet. Please do this manually via curl or backend logic.")
