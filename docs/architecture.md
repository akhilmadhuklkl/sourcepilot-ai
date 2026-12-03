# Architecture

SourcePilot AI uses a Next.js client for the workspace UI and a FastAPI service for document ingestion, retrieval, and grounded answering. PostgreSQL is optional for durable persistence; JSON files are used for lightweight local mode.

1. Upload a PDF and store the original file.
2. Extract page-aware text and metadata.
3. Split the text into overlapping chunks.
4. Generate Gemini embeddings and index chunks in Qdrant through its HTTP REST API.
5. Retrieve the top evidence chunks with filename, page, and score metadata.
6. Ask Gemini to answer only from the retrieved context and return page citations.
7. Use an extractive fallback when Gemini is unavailable, and refuse when evidence is insufficient.

The PDF parser is `pypdf`, which keeps local Windows development free of native PDF DLL requirements. The API exposes `/health` and `/system/status`; the frontend polls health and displays the current service state.
