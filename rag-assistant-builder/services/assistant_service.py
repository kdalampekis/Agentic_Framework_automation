# Create assistant_service.py to unify assistant logic
from modules.embedder import Embedder
from modules.rag_pipeline import RAGPipeline
from modules.prompt_utils import build_prompt
from modules.config import load_config


class AssistantService:
    def __init__(self, es_config: dict, index_name: str = "assistant_index"):
        self.embedder = Embedder()
        self.pipeline = RAGPipeline(
            index_name=index_name,
            es_host=es_config["host"],
            es_user=es_config["user"],
            es_password=es_config["password"]
        )

    def process_and_index(self, text: str, metadata: dict):
        chunks = self.embedder.process_document(text, metadata)
        self.pipeline.index_chunks(chunks)

    def retrieve_context(self, query_vector, k=5, metadata_filter=None, rerank_strategy="length"):
        results = self.pipeline.search(query_vector, k=k, metadata_filter=metadata_filter)
        reranked = self.pipeline.rerank_results(results, strategy=rerank_strategy)
        return reranked

    def generate_prompt(self, user_query: str, context: str, instructions: str, chat_history: str = "", language: str = "English"):
        return build_prompt(user_query, context, chat_history, instructions, language)

