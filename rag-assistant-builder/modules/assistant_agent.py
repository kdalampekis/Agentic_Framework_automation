from typing import Any

from ibm_watsonx_ai.foundation_models import Model
from modules.prompt_utils import build_prompt
from modules.rag_pipeline import RAGPipeline
from modules.embedder import Embedder
from modules.feedback_logger import log_feedback
from modules.feedback_db import save_chat_history
from modules.auth import (
    get_user_assistant_config,
    get_user_model_config,
    get_user_retrieval_config
)
import streamlit as st
from modules.utils import simulate_typing
import os
from dotenv import load_dotenv
from modules.event_logger import log_event
from modules.config import default_assistant_config

load_dotenv()

class AssistantAgent:
    def __init__(self):
        user_id = st.session_state.get("user_id", "anonymous")

        # --- Assistant Branding Config ---
        db_config = get_user_assistant_config(user_id) or {}
        branding_config = {**default_assistant_config, **db_config}
        st.session_state.assistant_config = branding_config
        for k, v in branding_config.items():
            st.session_state[k] = v

        self.assistant_title = branding_config["title"]
        self.assistant_intro = branding_config["welcome_message"]
        self.background_url = branding_config["background_path"]
        self.font_color = branding_config["font_color"]
        self.font_style = branding_config["font_style"]



        # --- Retrieval Config ---
        self.retrieval_cfg = get_user_retrieval_config(user_id) or {}
        st.session_state.retrieval_config = self.retrieval_cfg
        st.session_state.query_type = self.retrieval_cfg.get("query_type", "fact")
        st.session_state.prompt_style = self.retrieval_cfg.get("prompt_style", "default")

        # --- Model Config ---
        model_cfg = get_user_model_config(user_id) or {}
        self.model_id = model_cfg.get("gen_model_id", "meta-llama/llama-4-scout-17b-16e-instruct")
        st.session_state.gen_model_id = self.model_id
        st.session_state.qna_examples = model_cfg.get("qna_examples", "")

        self.model_params = {
            "decoding_method": model_cfg.get("decoding_method", "greedy"),
            "max_new_tokens": model_cfg.get("max_tokens", 800),
            "temperature": model_cfg.get("temperature", 0.7),
            "top_k": model_cfg.get("top_k_sample", 50),
            "top_p": model_cfg.get("top_p", 0.9),
            "repetition_penalty": 1.2,
            "stop_sequences": []
        }

        self.model = Model(
            model_id=self.model_id,
            params=self.model_params,
            credentials={
                "apikey": os.getenv("WATSONX_API_KEY"),
                "url": os.getenv("WATSONX_URL")
            },
            project_id=os.getenv("WATSONX_PROJECT_ID")
        )

        # --- Core Pipeline ---
        target_indexes = st.session_state.get("target_indexes", [])
        self.vector_index = target_indexes[0] if target_indexes else None
        self.access_level = st.session_state.get("user_access_level", "public")
        self.schema_fields = st.session_state.get("schema_fields", [])

        self.embedder = Embedder()
        self.pipeline = RAGPipeline(
            index_name=self.vector_index,
            es_host=os.getenv("ELASTICSEARCH_HOST"),
            es_user=os.getenv("ELASTICSEARCH_USERNAME"),
            es_password=os.getenv("ELASTICSEARCH_PASSWORD"),
            target_indexes=self.retrieval_cfg.get("target_indexes", [self.vector_index])
        )

    def query(self, user_input: str) -> tuple[Any, list[dict[str, str | None | Any]]]:
        chat_history = st.session_state.get("chat_history", [])
        previous_turns = "\n".join([
            f"User: {msg['content']}" if msg['role'] == 'user' else f"Assistant: {msg['content']}"
            for msg in chat_history[-5:]
        ])
        user_id = st.session_state.get("user_id", "anonymous")
        log_event(user_id, "query_submitted", f"User asked: {user_input}")

        chunks = self.pipeline.search(user_input, self.embedder)
        reranked = self.pipeline.rerank_results(chunks)

        # Step 2: Extract top sources
        sources = []
        seen_ids = set()
        for c in reranked[:5]:
            meta = c.get("metadata", {})
            doc_id = meta.get("doc_id")
            filename = meta.get("title", "Document")
            source_index = meta.get("source_index")

            if doc_id and doc_id not in seen_ids:
                seen_ids.add(doc_id)
                sources.append({
                    "id": doc_id,
                    "name": filename,
                    "index": source_index  # 👈 Add index here

                })

        # Step 3: Prepare the final context
        context = "\n---\n".join([c["text"] for c in reranked[:5]])

        if self.assistant_intro:
            context = f"{self.assistant_intro.strip()}\n\n---\n\n{context}"

        prompt = build_prompt(
            user_query=user_input,
            context=context,
            instructions=st.session_state.get("instructions", ""),
            chat_history=previous_turns,
            style=st.session_state.get("prompt_style", "default"),
            query_type=st.session_state.get("query_type", "fact")
        )

        result = self.model.generate(prompt=prompt)
        full_response = result["results"][0]["generated_text"]

        with st.chat_message("assistant"):
            font_color = st.session_state.get("#000000")
            font_family = st.session_state.get("font_style", "Sans-serif")
            simulate_typing(full_response, font_color=font_color, font_family=font_family)

        save_chat_history(user_id=user_id, role="user", message=user_input)
        save_chat_history(user_id=user_id, role="assistant", message=full_response)

        log_feedback(
            question=user_input,
            response=full_response,
            thumb="",
            comment="",
            user_role=self.access_level
        )
        print("[DEBUG] Extracted sources from reranked chunks:", sources)

        return full_response, sources


def create_agent() -> AssistantAgent:
    return AssistantAgent()
