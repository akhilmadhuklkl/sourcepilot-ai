import os
from dataclasses import asdict

from sourcepilot_api.embeddings import EmbeddingService
from sourcepilot_api.ingestion import TextChunk


class VectorStore:
    def __init__(self, collection_name: str = "sourcepilot_chunks_gemini") -> None:
        from qdrant_client import QdrantClient

        self.collection_name = collection_name
        self.embeddings = EmbeddingService()
        self.client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))

    def ensure_collection(self) -> None:
        from qdrant_client import models

        collections = {item.name for item in self.client.get_collections().collections}
        if self.collection_name not in collections:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.embeddings.dimensions, distance=models.Distance.COSINE
                ),
            )

    def index_chunks(self, document_id: str, filename: str, chunks: list[TextChunk]) -> int:
        from qdrant_client import models

        embedded_chunks = [(chunk, self.embeddings.embed(chunk.text)) for chunk in chunks]
        self.ensure_collection()
        points = [
            models.PointStruct(
                id=f"{document_id}:{chunk.chunk_index}",
                vector=vector,
                payload={"document_id": document_id, "filename": filename, **asdict(chunk)},
            )
            for chunk, vector in embedded_chunks
        ]
        if points:
            self.client.upsert(collection_name=self.collection_name, points=points)
        return len(points)

    def search(self, question: str, limit: int = 5) -> list[dict]:
        hits = self.client.query_points(
            collection_name=self.collection_name,
            query=self.embeddings.embed(question),
            limit=limit,
            with_payload=True,
        ).points
        return [{"score": hit.score, **(hit.payload or {})} for hit in hits]
