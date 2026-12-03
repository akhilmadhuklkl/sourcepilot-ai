# Architecture

SourcePilot AI will use a Next.js client for the workspace UI and a FastAPI service for document ingestion and retrieval.

1. Upload a PDF and store the original file.
2. Extract page-aware text and metadata.
3. Split the text into overlapping chunks.
4. Generate embeddings and index chunks in Qdrant.
5. Retrieve and rerank relevant evidence for each question.
6. Generate a streaming answer with filename and page citations.
7. Refuse to answer when evidence is insufficient.
