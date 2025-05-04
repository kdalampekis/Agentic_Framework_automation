# Create UI controls for model settings in a reusable module: model_config.py

import streamlit as st
from modules.watsonx_config import get_generation_models


def render():
    st.subheader("🧠 Model & Retrieval Configuration")
    model_choices = get_generation_models()

    print(model_choices)
    with st.form("model_config_form"):
        st.selectbox("Embedding Model", ["MiniLM (default)", "BGE", "OpenAI"], key="embedding_model")
        if not model_choices:
            st.warning("⚠️ No models available. Check API key or Watsonx permissions.")
        else:
            st.selectbox("Text Generation Model", model_choices, key="gen_model", index=0)
        st.slider("Top K (retrieval count)", 1, 20, 5, 1, key="top_k")
        st.slider("Max Tokens", 100, 2000, 800, 50, key="max_tokens")
        st.slider("Temperature", 0.0, 1.5, 0.7, 0.1, key="temperature")
        st.slider("Top-p (nucleus sampling)", 0.0, 1.0, 0.9, 0.05, key="top_p")
        st.slider("Top-k Sampling", 0, 100, 50, 5, key="top_k_sample")
        st.checkbox("Boost on Metadata (Policy / Section)", value=True, key="boost_metadata")

        st.markdown("### 💡 QnA Prompt Examples")
        st.text_area(
            "Add QnA examples...",
            key="qna_examples",
            placeholder="""Q: What is covered in the Gold plan?
        A: The Gold plan includes...

        Q: How do I file a claim?
        A: Visit our portal and upload your documents."""
        )

        submitted = st.form_submit_button("Save Configuration")
        if submitted:
            st.success("✅ Model settings saved to session.")