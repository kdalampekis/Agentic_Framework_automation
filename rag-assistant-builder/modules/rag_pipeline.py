from elasticsearch import Elasticsearch
from typing import List, Dict
import streamlit as st
from modules.query_utils import expand_query_with_synonyms
from modules.summarizer import summarize_text


def classify_query_type(query: str) -> str:
    query = query.lower()
    if any(word in query for word in ["difference", "vs", "compare", "better than"]):
        return "compare"
    if any(word in query for word in ["summarize", "overview", "key points", "brief"]):
        return "summary"
    if any(word in query for word in ["how", "when", "what", "who", "does", "is", "can"]):
        return "fact"
    return "fact"


class RAGPipeline:
    def __init__(self, index_name: str, es_host: str, es_user: str, es_password: str, target_indexes=None):
        self.index_name = index_name
        self.target_indexes = target_indexes or [index_name]
        self.client = Elasticsearch(
            es_host,
            basic_auth=(es_user, es_password),
            verify_certs=False,
            request_timeout=60
        )


    def index_chunks(self, docs: List[Dict]):
        for i, doc in enumerate(docs):
            body = {
                "text": doc["text"],
                "vector": doc["vector"],
                "metadata": doc.get("metadata", {})
            }
            self.client.index(index=self.index_name, id=f"{self.index_name}_{i}", document=body)

    def search(self, user_query: str, embedder, metadata_filter: Dict = None) -> List[Dict]:
        cfg = st.session_state.get("retrieval_config", {})
        if cfg.get("expand_query", False):
            user_query = expand_query_with_synonyms(user_query)

        query_type = cfg.get("query_type", "auto")
        if query_type == "auto":
            query_type = classify_query_type(user_query)
        st.session_state.query_type = query_type

        query_vector = embedder.embedding_model.encode(user_query).tolist()

        top_k = cfg.get("top_k", 5)
        use_hybrid = cfg.get("use_hybrid", True)
        hybrid_weight = cfg.get("hybrid_weight", 0.5)
        similarity_threshold = cfg.get("similarity_threshold", 0.75)
        filter_logic = cfg.get("metadata_filter_logic", "AND")
        semantic_filter = cfg.get("semantic_filter_term", "").lower()
        summarize = cfg.get("summarize_chunks", False)
        indexes_to_search = self.target_indexes

        all_results = []

        for index in indexes_to_search:
            base_query = {
                "knn": {
                    "field": "vector",
                    "query_vector": query_vector,
                    "k": top_k,
                    "num_candidates": 100
                }
            }

            bool_filters = []
            if metadata_filter:
                for k, v in metadata_filter.items():
                    bool_filters.append({"term": {f"metadata.{k}": v}})
            if semantic_filter:
                bool_filters.append({"match_phrase": {"text": semantic_filter}})

            if bool_filters:
                base_query["query"] = {
                    "bool": {
                        "filter" if filter_logic == "AND" else "should": bool_filters
                    }
                }

            res = self.client.search(index=index, **base_query)

            for hit in res["hits"]["hits"]:
                source = hit["_source"]
                meta = source.get("metadata", {})
                doc_id = meta.get("doc_id")
                title = meta.get("title", "Document")

                if doc_id:
                    meta["source_link"] = f"/preview/{doc_id}"
                    meta["source_title"] = title
                    meta["source_index"] = f"{index}_raw"

                if summarize and "summary" not in meta:
                    meta["summary"] = summarize_text(source["text"][:1000])

                source["metadata"] = meta
                source["_score"] = hit.get("_score", 1.0)

                access_level = meta.get("access_level", "public")
                user_role = st.session_state.get("user_access_level", "public")

                if access_level != user_role:
                    continue

                if source["_score"] >= similarity_threshold:
                    all_results.append(source)

        if use_hybrid:
            for r in all_results:
                keyword_score = r.get("metadata", {}).get("keyword_score", 0.0)
                vector_score = r.get("_score", 0.0)
                fused = hybrid_weight * vector_score + (1 - hybrid_weight) * keyword_score
                r["_score_fused"] = fused
            all_results = sorted(all_results, key=lambda x: x["_score_fused"], reverse=True)

        return all_results

    def rerank_results(self, results: List[Dict], strategy: str = "length") -> List[Dict]:
        cfg = st.session_state.get("retrieval_config", {})
        strategy = cfg.get("rerank_strategy", strategy)
        dedup = cfg.get("deduplicate", True)

        if strategy == "length":
            results = sorted(results, key=lambda x: len(x["text"]), reverse=True)
        elif strategy == "metadata-rich":
            results = sorted(results, key=lambda x: len(x.get("metadata", {}).keys()), reverse=True)
        elif strategy == "vector-score":
            results = sorted(results, key=lambda x: x.get("_score", 1.0), reverse=True)

        if dedup:
            seen = set()
            deduped = []
            for r in results:
                t = r["text"].strip()
                if t not in seen:
                    seen.add(t)
                    deduped.append(r)
            results = deduped

        return results
