import streamlit as st
from modules import assistant_manager, file_handler, config, chat_feedback, model_config, retrieval_config
from modules.utils import simulate_typing
from modules.rag_pipeline import RAGPipeline
from modules.embedder import Embedder
from modules.prompt_utils import build_prompt

# ----------------------------------------
# 🌐 Streamlit App Configuration
# ----------------------------------------
st.set_page_config(
    page_title="Agent Platform",
    page_icon="🤖",
    layout="wide"
)

# ----------------------------------------
# 📌 Sidebar Navigation
# ----------------------------------------
st.sidebar.title("🧠 Agent Platform")
page = st.sidebar.radio("Navigate", [
    "🏗️ Build Assistant",
    "📁 Knowledge Base",
    "🔍 Retrieval Settings",
    "🧠 Model Settings",
    "💬 Chat Assistant",
    "⚙️ Global Settings"
])

# ----------------------------------------
# 📍 Page Router
# ----------------------------------------
if page == "🏗️ Build Assistant":
    assistant_manager.render()

elif page == "📁 Knowledge Base":
    file_handler.render()

elif page == "🔍 Retrieval Settings":
    retrieval_config.render()

elif page == "🧠 Model Settings":
    model_config.render()

elif page == "💬 Chat Assistant":
    st.title("💬 Chat with Your Assistant")
    st.sidebar.selectbox("🔐 User Role", ["public", "internal", "admin"], key="user_access_level")

    embedder = Embedder()
    pipeline = RAGPipeline(
        index_name=st.session_state.get("vector_index_name", "default_vector_index"),
        es_host="https://your-es-host",
        es_user="your-username",
        es_password="your-password"
    )

    user_input = st.chat_input("Ask me anything...")
    if user_input:
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.spinner("Retrieving..."):
            results = pipeline.search(user_input, embedder)
            reranked = pipeline.rerank_results(results)
            context_blocks = []
            for r in reranked[:3]:
                link = r.get("metadata", {}).get("source_link")
                title = r.get("metadata", {}).get("source_title", "View document")
                summary = r.get("metadata", {}).get("summary")
                preview = f"📄 **Source:** [{title}]({link})" if link else ""
                if summary:
                    preview += f"\\n📝 **Summary:** {summary}"
                context_blocks.append(f"{preview}\\n{r['text']}")

            # 🧵 Join and compress context if needed
            context = "\\n\\n---\\n\\n".join(context_blocks)
            compress_enabled = st.session_state.retrieval_config.get("compress_context", False)
            max_tokens = st.session_state.retrieval_config.get("max_context_tokens", 16000)
            if compress_enabled and len(context.split()) > max_tokens:
                from modules.summarizer import summarize_text
                st.info("⚠️ Compressing long context...")
                context = summarize_text(context)

            # Grab query type + prompt style
            query_type = st.session_state.get("query_type", "fact")
            style = st.session_state.retrieval_config.get("prompt_style", "default")
            prompt = build_prompt(user_query=user_input, context=context, chat_history="", style=style, query_type=query_type)

            final_answer = simulate_typing(prompt)  # temporary until LLM integration
            st.session_state.chat_history.append({"role": "assistant", "content": final_answer})

        st.markdown("---")
        chat_feedback.render_feedback(question=user_input, response=final_answer)

    for msg in st.session_state.get("chat_history", []):
        if msg["role"] == "user":
            st.chat_message("user").markdown(msg["content"])
        else:
            st.chat_message("assistant").markdown(msg["content"])

elif page == "⚙️ Global Settings":
    st.title("⚙️ Platform Configurations")
    config.export_assistant_config()