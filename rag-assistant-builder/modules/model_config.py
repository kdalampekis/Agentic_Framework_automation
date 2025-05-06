import json
import os
import streamlit as st
from modules.auth import save_model_config, get_user_model_config

CACHED_MODEL_PATH = "cached_models.json"

def render():
    st.subheader("🧠 Model & Generation Configuration")

    # --- Load cached models for dropdown ---
    if not os.path.exists(CACHED_MODEL_PATH):
        st.error("❌ Missing cached model file.")
        return

    with open(CACHED_MODEL_PATH, "r") as f:
        model_mapping = json.load(f)

    model_names = list(model_mapping.keys())

    # --- Load model config from DB or defaults ---
    user_id = st.session_state.get("user_id")
    db_config = get_user_model_config(user_id) if user_id else {}

    defaults = {
        "embedding_model": "MiniLM (default)",
        "gen_model_id": list(model_mapping.values())[0] if model_mapping else "",
        "top_k": 5,
        "max_tokens": 800,
        "temperature": 0.7,
        "top_p": 0.9,
        "top_k_sample": 50,
        "boost_metadata": True,
        "qna_examples": ""
    }

    model_config = {**defaults, **db_config}

    # --- Inject to session state if not already there ---
    for key, val in model_config.items():
        if key not in st.session_state:
            st.session_state[key] = val

    with st.form("model_config_form"):
        # Embedding Model
        st.selectbox("Embedding Model", ["MiniLM (default)", "BGE", "OpenAI"],
                     index=["MiniLM (default)", "BGE", "OpenAI"].index(st.session_state.embedding_model),
                     key="embedding_model")

        # Text Generation Model (reverse-lookup to find correct name)
        default_gen_model_id = st.session_state.get("gen_model_id")
        default_name = next((name for name, mid in model_mapping.items() if mid == default_gen_model_id),
                            model_names[0])
        selected_name = st.selectbox("Text Generation Model", model_names,
                                     index=model_names.index(default_name),
                                     key="gen_model")
        selected_model_id = model_mapping[selected_name]
        st.session_state.gen_model_id = selected_model_id

        # Generation & Retrieval Parameters
        st.slider("Top K (retrieval count)", 1, 20, st.session_state.top_k, 1, key="top_k")
        st.slider("Max Tokens", 100, 2000, value=st.session_state.get("max_tokens", 800), step=50, key="max_tokens")
        st.slider("Temperature", 0.0, 1.5, st.session_state.temperature, 0.1, key="temperature")
        st.slider("Top-p (nucleus sampling)", 0.0, 1.0, st.session_state.top_p, 0.05, key="top_p")
        st.slider("Top-k Sampling", 0, 100, st.session_state.top_k_sample, 5, key="top_k_sample")
        st.checkbox("Boost on Metadata (Policy / Section)", value=st.session_state.boost_metadata,
                    key="boost_metadata")

        # Prompting Examples
        st.markdown("### 💡 QnA Prompt Examples")
        st.text_area("Add QnA examples...", key="qna_examples",
                     value=st.session_state.qna_examples,
                     placeholder="""Q: What is covered in the Gold plan?\nA: The Gold plan includes...""")

        # --- Submit + Save ---
        if st.form_submit_button("Save Configuration"):
            updated_config = {
                "embedding_model": st.session_state.embedding_model,
                "gen_model_id": st.session_state.gen_model_id,
                "top_k": st.session_state.top_k,
                "max_tokens": st.session_state.max_tokens,
                "temperature": st.session_state.temperature,
                "top_p": st.session_state.top_p,
                "top_k_sample": st.session_state.top_k_sample,
                "boost_metadata": st.session_state.boost_metadata,
                "qna_examples": st.session_state.qna_examples
            }

            if user_id:
                save_model_config(user_id, updated_config)
            st.success(f"✅ Model `{selected_model_id}` saved and synced with your profile.")
