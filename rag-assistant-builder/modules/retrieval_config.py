import streamlit as st
from modules.auth import save_retrieval_config, get_user_retrieval_config

import sqlite3

def get_user_indexes(user_id: str):
    try:
        conn = sqlite3.connect("data/assistant_feedback.db")
        cursor = conn.cursor()
        cursor.execute("SELECT vector_index FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        return [row[0]] if row and row[0] else []
    except Exception as e:
        st.warning(f"Failed to load user's index: {e}")
        return []


def render():
    st.title("🔍 Retrieval Settings")
    st.markdown("Configure how your assistant searches, filters, and prioritizes knowledge chunks.")

    user_id = st.session_state.get("user_id")

    # --- Load from DB or use defaults ---
    defaults = {
        "use_hybrid": True,
        "hybrid_weight": 0.5,
        "rerank_strategy": "length",
        "similarity_threshold": 0.75,
        "top_k": 5,
        "expand_query": False,
        "deduplicate": True,
        "chunk_join_count": 3,
        "show_debug": False,
        "highlight_exact_matches": False,
        "metadata_filter_logic": "AND",
        "semantic_filter_term": "",
        "query_type": "auto",
        "compress_context": False,
        "prompt_style": "default",
        "target_indexes": [],
        "summarize_chunks": False,
        "max_context_tokens": 8000
    }

    db_config = get_user_retrieval_config(user_id) if user_id else {}
    merged_config = {**defaults, **db_config}

    # Initialize session only once
    if "retrieval_config" not in st.session_state:
        st.session_state.retrieval_config = merged_config

    config = st.session_state.retrieval_config
    user_id = st.session_state.get("user_id")
    user_indexes = get_user_indexes(user_id)

    with st.form("retrieval_form"):
        st.markdown("### 🔗 Search Behavior")
        st.checkbox("Enable Hybrid Search (Vector + Keyword)", value=config["use_hybrid"], key="use_hybrid")
        st.slider("Top K Results", 1, 30, config["top_k"], 1, key="top_k")
        st.slider("Vector vs Keyword Fusion Weight", 0.0, 1.0, config["hybrid_weight"], 0.05, key="hybrid_weight")
        st.slider("Minimum Similarity Threshold", 0.0, 1.0, config["similarity_threshold"], 0.01, key="similarity_threshold")

        st.markdown("### 📋 Metadata & Semantic Filtering")
        st.radio("Filter Logic", ["AND", "OR"], index=["AND", "OR"].index(config["metadata_filter_logic"]), key="metadata_filter_logic")
        st.text_input("Semantic Filter (e.g., only chunks about X)", value=config["semantic_filter_term"], key="semantic_filter_term")

        st.markdown("### 📊 Chunk Ranking & Scoring")
        st.selectbox("Re-ranking Strategy", ["length", "metadata-rich", "vector-score"],
                     index=["length", "metadata-rich", "vector-score"].index(config["rerank_strategy"]),
                     key="rerank_strategy")
        st.checkbox("Remove Duplicate Chunks", value=config["deduplicate"], key="deduplicate")
        st.radio("Join Top N Chunks for Prompt", [1, 3, 5], index=[1, 3, 5].index(config["chunk_join_count"]), key="chunk_join_count")

        st.markdown("### 🧠 Query Logic & Prompt Handling")
        st.radio("Query Type", ["auto", "fact", "summary", "compare"], key="query_type")
        st.selectbox("Prompt Style", ["default", "brief", "empathetic", "technical"], key="prompt_style")
        st.checkbox("Expand Query with Synonyms", value=config["expand_query"], key="expand_query")

        st.markdown("### 🧠 Advanced Retrieval Controls")
        st.checkbox("🧵 Compress Long Context if too big", value=config["compress_context"], key="compress_context")
        st.slider("🧵 Max Context Tokens", min_value=2000, max_value=32000, value=config["max_context_tokens"], key="max_context_tokens")
        user_id = st.session_state.get("user_id")
        user_indexes = get_user_indexes(user_id) if user_id else []
        st.multiselect("Target Indexes to Search", options=user_indexes,
                       default=config.get("target_indexes", user_indexes[:1]),  # default = first index
                       key="target_indexes")

        st.checkbox("Summarize Results on Hover", value=config["summarize_chunks"], key="summarize_chunks")

        st.markdown("### 🛠️ Developer Tools")
        st.checkbox("Show Score & Metadata in Results", value=config["show_debug"], key="show_debug")
        st.checkbox("Highlight Exact Matches", value=config["highlight_exact_matches"], key="highlight_exact_matches")

        if st.form_submit_button("💾 Save Settings"):
            updated_config = {
                "use_hybrid": st.session_state.use_hybrid,
                "hybrid_weight": st.session_state.hybrid_weight,
                "rerank_strategy": st.session_state.rerank_strategy,
                "similarity_threshold": st.session_state.similarity_threshold,
                "top_k": st.session_state.top_k,
                "expand_query": st.session_state.expand_query,
                "deduplicate": st.session_state.deduplicate,
                "chunk_join_count": st.session_state.chunk_join_count,
                "show_debug": st.session_state.show_debug,
                "highlight_exact_matches": st.session_state.highlight_exact_matches,
                "metadata_filter_logic": st.session_state.metadata_filter_logic,
                "semantic_filter_term": st.session_state.semantic_filter_term,
                "query_type": st.session_state.query_type,
                "compress_context": st.session_state.compress_context,
                "prompt_style": st.session_state.prompt_style,
                "target_indexes": st.session_state.target_indexes,
                "summarize_chunks": st.session_state.summarize_chunks,
                "max_context_tokens": st.session_state.max_context_tokens
            }

            st.session_state.retrieval_config = updated_config

            if user_id:
                save_retrieval_config(user_id, updated_config)

            st.success("✅ Retrieval settings saved and stored in database.")
