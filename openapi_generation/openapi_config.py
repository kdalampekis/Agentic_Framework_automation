import streamlit as st
import json
from llm_filter import filter_relevant_curls, generate_openapi_description
from openapi_builder import generate_openapi_spec

def render():
    st.set_page_config(page_title="OpenAPI Generator", layout="wide")
    st.title("🛠️ OpenAPI Generator from cURL Logs")

    # Step 1: Action Description
    action_description = st.text_input(
        "🔍 What action did the user perform?",
        placeholder="e.g. Send an email via Gmail"
    )

    # Step 2: Paste raw cURLs
    raw_curls = st.text_area(
        "📋 Paste captured cURL commands below:",
        height=300,
        placeholder="curl -X POST ..."
    )

    # Step 3: Filter with LLM
    if st.button("🔍 Filter Relevant cURLs"):
        if not action_description or not raw_curls:
            st.warning("Please provide both an action description and cURL commands.")
        else:
            with st.spinner("Asking LLM to identify relevant requests..."):
                relevant_curls, reasoning = filter_relevant_curls(action_description, raw_curls)
            st.session_state["relevant_curls"] = relevant_curls
            st.session_state["reasoning"] = reasoning

    # Display filtered cURLs
    if "relevant_curls" in st.session_state:
        st.subheader("✅ Relevant cURL(s) Selected")
        for i, curl in enumerate(st.session_state["relevant_curls"]):
            st.code(curl, language="bash")

        if st.session_state.get("reasoning"):
            st.markdown("**LLM Reasoning:**")
            st.markdown(st.session_state["reasoning"])

    # Step 4: Generate OpenAPI Spec(s)
    if st.button("📄 Generate OpenAPI Specs for All"):
        relevant_curls = st.session_state.get("relevant_curls", [])
        if not relevant_curls:
            st.warning("No cURLs to process. Please filter first.")
        else:
            for idx, curl in enumerate(relevant_curls):
                with st.spinner(f"Generating OpenAPI for cURL #{idx + 1}..."):
                    try:
                        openapi_spec = generate_openapi_spec([curl])
                        description = generate_openapi_description(curl) or "No description available."

                        openapi_spec["info"]["title"] = f"Action {idx + 1}"
                        openapi_spec["info"]["description"] = description

                        st.subheader(f"📘 OpenAPI Spec for Action #{idx + 1}")
                        st.markdown(f"**Summary:** {description}")
                        st.code(json.dumps(openapi_spec, indent=2), language="json")
                        st.download_button(
                            f"⬇️ Download Spec #{idx + 1}",
                            json.dumps(openapi_spec, indent=2),
                            file_name=f"openapi_action_{idx + 1}.json",
                            mime="application/json"
                        )
                    except Exception as e:
                        st.error(f"❌ Failed to generate OpenAPI for cURL #{idx + 1}: {e}")
