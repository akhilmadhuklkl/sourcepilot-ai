import hashlib
import math
import os
import re


class EmbeddingService:
    """Create embeddings, using Gemini in production and a deterministic local fallback."""

    def __init__(self, dimensions: int = 384) -> None:
        self.dimensions = dimensions
        self.api_key = os.getenv("GEMINI_API_KEY")

    def embed(self, text: str) -> list[float]:
        if self.api_key:
            from google import genai
            from google.genai import types

            with genai.Client(api_key=self.api_key) as client:
                response = client.models.embed_content(
                    model=os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001"),
                    contents=text,
                    config=types.EmbedContentConfig(output_dimensionality=self.dimensions),
                )
            values = list(response.embeddings[0].values)
            self.dimensions = len(values)
            return values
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
