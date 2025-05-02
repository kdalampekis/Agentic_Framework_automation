from typing import List, Dict
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter


class Embedder:
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2", chunk_size: int = 500, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = SentenceTransformer(model_name)

    def chunk_text(self, text: str) -> List[str]:
        splitter = RecursiveCharacterTextSplitter(chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap)
        chunks = splitter.split_text(text)
        return chunks

    def embed_chunks(self, chunks: List[str]) -> List[Dict]:
        embeddings = self.embedding_model.encode(chunks, convert_to_numpy=True).tolist()
        return [{"text": chunk, "vector": vector} for chunk, vector in zip(chunks, embeddings)]

    def process_document(self, text: str, metadata: Dict) -> List[Dict]:
        chunks = self.chunk_text(text)
        embedded = self.embed_chunks(chunks)
        for item in embedded:
            item["metadata"] = metadata
        return embedded

    def process_document_with_link(self, text: str, metadata: Dict, doc_id: str, filename: str) -> List[Dict]:
        chunks = self.chunk_text(text)
        embedded = self.embed_chunks(chunks)
        for i, item in enumerate(embedded):
            item["metadata"] = {
                **metadata,
                "doc_id": doc_id,
                "title": filename,
                "chunk_index": i + 1
            }
        return embedded