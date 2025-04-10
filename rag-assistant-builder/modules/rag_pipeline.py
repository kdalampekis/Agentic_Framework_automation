from elasticsearch import Elasticsearch
from typing import List, Dict


class RAGPipeline:
    def __init__(self, index_name: str, es_host: str, es_user: str, es_password: str):
        self.index_name = index_name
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

    def search(self, query_vector: List[float], k: int = 5, metadata_filter: Dict = None) -> List[Dict]:
        query = {
            "knn": {
                "field": "vector",
                "query_vector": query_vector,
                "k": k,
                "num_candidates": 100
            }
        }

        if metadata_filter:
            query["query"] = {
                "bool": {
                    "filter": [{"term": {f"metadata.{k}": v}} for k, v in metadata_filter.items()]
                }
            }

        res = self.client.search(index=self.index_name, **query)
        return [hit["_source"] for hit in res["hits"]["hits"]]

    def rerank_results(self, results: List[Dict], strategy: str = "length") -> List[Dict]:
        if strategy == "length":
            return sorted(results, key=lambda x: len(x["text"]), reverse=True)
        elif strategy == "metadata_boost":
            return sorted(results, key=lambda x: len(x.get("metadata", {}).keys()), reverse=True)
        # Add other strategies as needed
        return results


