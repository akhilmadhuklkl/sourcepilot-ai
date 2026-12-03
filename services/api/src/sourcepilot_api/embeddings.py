import hashlib
import math
import os
import re


class EmbeddingService:
    """Create embeddings, using OpenAI in production and a deterministic local fallback."""

    def __init__(self, dimensions: int = 384) -> None:
        self.dimensions = dimensions
        self.api_key = os.getenv("OPENAI_API_KEY")

    def embed(self, text: str) -> list[float]:
        if self.api_key:
            from openai import OpenAI

            response = OpenAI(api_key=self.api_key).embeddings.create(
                model=os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"), input=text
            )
            return response.data[0].embedding
        return self._local_embedding(text)

    def _local_embedding(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        words = re.findall(r"[a-z0-9]+", text.lower())
        for word in words:
            digest = hashlib.sha256(word.encode()).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimensions
            vector[index] += 1.0 if digest[4] % 2 else -1.0
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
