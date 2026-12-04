import os
from dataclasses import asdict
from uuid import NAMESPACE_URL, uuid5

import httpx

from sourcepilot_api.embeddings import EmbeddingService
from sourcepilot_api.ingestion import TextChunk


class VectorStore:
    def __init__(self, collection_name: str = "sourcepilot_chunks_gemini") -> None:
        self.collection_name = collection_name
        self.embeddings = EmbeddingService()
        self.base_url = os.getenv("QDRANT_URL", "http://localhost:6333").rstrip("/")

    def ensure_collection(self) -> None:
        response = httpx.get(f"{self.base_url}/collections/{self.collection_name}", timeout=10)
        if response.status_code == 200:
            return
        if response.status_code != 404:
            response.raise_for_status()
        created = httpx.put(f"{self.base_url}/collections/{self.collection_name}", json={"vectors": {"size": self.embeddings.dimensions, "distance": "Cosine"}}, timeout=10)
        created.raise_for_status()

    def index_chunks(self, document_id: str, filename: str, chunks: list[TextChunk]) -> int:
        embedded_chunks = [(chunk, self.embeddings.embed(chunk.text)) for chunk in chunks]
        self.ensure_collection()
        points = [{"id": str(uuid5(NAMESPACE_URL, f"{document_id}:{chunk.chunk_index}")), "vector": vector, "payload": {"document_id": document_id, "filename": filename, **asdict(chunk)}} for chunk, vector in embedded_chunks]
        if points:
            response = httpx.put(f"{self.base_url}/collections/{self.collection_name}/points", json={"points": points}, timeout=30)
            response.raise_for_status()
        return len(points)

    def search(self, question: str, limit: int = 5) -> list[dict]:
        self.ensure_collection()
        response = httpx.post(f"{self.base_url}/collections/{self.collection_name}/points/query", json={"query": self.embeddings.embed(question), "limit": limit, "with_payload": True}, timeout=30)
        if response.status_code >= 400:
            raise RuntimeError(f"Qdrant query failed ({response.status_code}): {response.text[:500]}")
        return [{"score": hit.get("score", 0), **(hit.get("payload") or {})} for hit in response.json().get("result", {}).get("points", [])]

    def delete_document(self, document_id: str) -> None:
        self.ensure_collection()
        response = httpx.post(
            f"{self.base_url}/collections/{self.collection_name}/points/delete",
            json={"filter": {"must": [{"key": "document_id", "match": {"value": document_id}}]}},
            timeout=30,
        )
        response.raise_for_status()
