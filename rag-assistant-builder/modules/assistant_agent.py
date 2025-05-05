from typing import List
from langchain.schema import Document
from langchain.vectorstores.elasticsearch import ElasticsearchStore
from langchain.embeddings import HuggingFaceEmbeddings
from ibm_watsonx_ai.foundation_models import Model
from modules.prompt_utils import build_prompt
from modules.rag_pipeline import RAGPipeline
from modules.embedder import Embedder
from modules.feedback_logger import log_feedback
from modules.feedback_db import save_chat_history
from modules.auth import get_user_assistant_config
import streamlit as st
import time
import os
from dotenv import load_dotenv
from modules.event_logger import log_event

load_dotenv()

class AssistantAgent:
    def __init__(self):
        user_id = st.session_state.get("user_id", "anonymous")

        # Load assistant config from DB
        db_config = get_user_assistant_config(user_id) or {}

        # Default fallback config
        default_config = {
            "title": "My Assistant",
            "welcome_message": "Hello! How can I help you today?",
            "instructions": "",
            "background_type": None,
            "background_path": None
        }

        # Merge DB config with defaults
        merged_config = {**default_config, **db_config}

        # Store in session state
        st.session_state.assistant_config = merged_config

        # Flatten config into keys for easy access
        st.session_state["assistant_title"] = merged_config["title"]
        st.session_state["assistant_intro"] = merged_config["welcome_message"]
        st.session_state["instructions"] = merged_config["instructions"]
        st.session_state["background_type"] = merged_config["background_type"]
        st.session_state["background_url"] = merged_config["background_path"]

        self.vector_index = st.session_state.get("vector_index_name")
        self.retrieval_cfg = st.session_state.get("retrieval_config", {})
        self.schema_fields = st.session_state.get("schema_fields", [])
        self.access_level = st.session_state.get("user_access_level", "public")

        self.assistant_title = st.session_state["assistant_title"]
        self.assistant_intro = st.session_state["assistant_intro"]
        self.background_url = st.session_state["background_url"]

        self.model_id = st.session_state.get("gen_model_id") or "meta-llama/llama-4-scout-17b-16e-instruct"
        self.model_params = {
            "decoding_method": st.session_state.get("decoding_method", "greedy"),
            "max_new_tokens": st.session_state.get("max_tokens", 800),
            "temperature": st.session_state.get("temperature", 0.7),
            "top_k": st.session_state.get("top_k_sample", 50),
            "top_p": st.session_state.get("top_p", 0.9),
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

        self.embedder = Embedder()
        self.pipeline = RAGPipeline(
            index_name=self.vector_index,
            es_host=os.getenv("ELASTICSEARCH_HOST"),
            es_user=os.getenv("ELASTICSEARCH_USERNAME"),
            es_password=os.getenv("ELASTICSEARCH_PASSWORD")
        )

    def query(self, user_input: str) -> str:
        chat_history = st.session_state.get("chat_history", [])
        previous_turns = "\n".join([
            f"User: {msg['content']}" if msg['role'] == 'user' else f"Assistant: {msg['content']}"
            for msg in chat_history[-5:]
        ])
        user_id = st.session_state.get("user_id", "anonymous")
        log_event(user_id, "query_submitted", f"User asked: {user_input}")

        chunks = self.pipeline.search(user_input, self.embedder)
        reranked = self.pipeline.rerank_results(chunks)
        context = "\n---\n".join([c["text"] for c in reranked[:5]])

        # Prefix context with intro / branding
        if self.assistant_intro:
            context = f"{self.assistant_intro.strip()}\n\n---\n\n{context}"

        prompt = build_prompt(
            user_query=user_input,
            context=context,
            instructions=st.session_state.get("instructions", ""),
            chat_history=previous_turns,
            language=st.session_state.get("language", "English"),
            style=st.session_state.get("tone_style", "default"),
            query_type=st.session_state.get("query_type", "fact")
        )

        result = self.model.generate(prompt=prompt)
        full_response = result["results"][0]["generated_text"]

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            current_output = ""
            for char in full_response:
                current_output += char
                message_placeholder.markdown(current_output)
                time.sleep(0.01)

        save_chat_history(user_id=user_id, role="user", message=user_input)
        save_chat_history(user_id=user_id, role="assistant", message=full_response)

        log_feedback(
            question=user_input,
            response=full_response,
            thumb="",
            comment="",
            user_role=st.session_state.get("user_access_level", "public")
        )

        return full_response


def create_agent() -> AssistantAgent:
    return AssistantAgent()
