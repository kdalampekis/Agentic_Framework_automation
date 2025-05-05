import json
import os
import streamlit as st

CACHED_MODEL_PATH = "cached_models.json"

def render():
    st.subheader("🧠 Model & Retrieval Configuration")

    # Load cached models
    if not os.path.exists(CACHED_MODEL_PATH):
        st.error("❌ Missing cached model file.")
        return

    with open(CACHED_MODEL_PATH, "r") as f:
        model_mapping = json.load(f)  # format: { "Flan T5 XL": "google/flan-t5-xl", ... }

    model_names = list(model_mapping.keys())

    with st.form("model_config_form"):
        st.selectbox("Embedding Model", ["MiniLM (default)", "BGE", "OpenAI"], key="embedding_model")

        if not model_names:
            st.warning("⚠️ No models available.")
        else:
            selected_name = st.selectbox("Text Generation Model", model_names, key="gen_model")
            selected_model_id = model_mapping[selected_name]
            st.session_state["gen_model_id"] = selected_model_id  # ✅ Correctly store model ID only

        # Other config sliders...
        st.slider("Top K (retrieval count)", 1, 20, 5, 1, key="top_k")
        st.slider("Max Tokens", 100, 2000, 800, 50, key="max_tokens")
        st.slider("Temperature", 0.0, 1.5, 0.7, 0.1, key="temperature")
        st.slider("Top-p (nucleus sampling)", 0.0, 1.0, 0.9, 0.05, key="top_p")
        st.slider("Top-k Sampling", 0, 100, 50, 5, key="top_k_sample")
        st.checkbox("Boost on Metadata (Policy / Section)", value=True, key="boost_metadata")

        st.markdown("### 💡 QnA Prompt Examples")
        st.text_area("Add QnA examples...", key="qna_examples", placeholder="""Q: What is covered in the Gold plan?
A: The Gold plan includes...""")

        submitted = st.form_submit_button("Save Configuration")
        if submitted:
            st.success(f"✅ Model `{selected_model_id}` saved to session.")
