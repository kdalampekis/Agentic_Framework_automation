# Create UI controls for model settings in a reusable module: model_config.py

import streamlit as st

def render():
    st.subheader("🧠 Model & Retrieval Configuration")

    with st.form("model_config_form"):
        st.selectbox("Embedding Model", ["MiniLM (default)", "BGE", "OpenAI"], key="embedding_model")
        st.slider("Top K (retrieval count)", 1, 20, 5, 1, key="top_k")
        st.slider("Max Tokens", 100, 2000, 800, 50, key="max_tokens")
        st.slider("Temperature", 0.0, 1.5, 0.7, 0.1, key="temperature")
        st.slider("Top-p (nucleus sampling)", 0.0, 1.0, 0.9, 0.05, key="top_p")
        st.slider("Top-k Sampling", 0, 100, 50, 5, key="top_k_sample")
        st.checkbox("Boost on Metadata (Policy / Section)", value=True, key="boost_metadata")

        submitted = st.form_submit_button("Save Configuration")
        if submitted:
            st.success("✅ Model settings saved to session.")

