from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from sourcepilot_api.ingestion import chunk_pages, extract_pages, save_manifest

MAX_FILE_SIZE = 50 * 1024 * 1024
UPLOAD_DIR = Path("data/uploads")
INDEX_DIR = Path("data/index")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="SourcePilot AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "sourcepilot-api"}


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)) -> dict:  # noqa: B008
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF must be smaller than 50 MB.")

    document_id = str(uuid4())
    destination = UPLOAD_DIR / f"{document_id}.pdf"
    destination.write_bytes(content)

    try:
        pages_text = extract_pages(content)
        chunks = chunk_pages(pages_text)
        pages = [
            {"page_number": page.page_number, "character_count": len(page.text)}
            for page in pages_text
        ]
        save_manifest(INDEX_DIR / f"{document_id}.json", pages_text, chunks)
    except Exception as error:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="The PDF could not be read.") from error

    return {
        "id": document_id,
        "filename": file.filename or "untitled.pdf",
        "status": "ready",
        "page_count": len(pages),
        "pages": pages,
        "chunk_count": len(chunks),
        "chunk_preview": [
            {"page_number": chunk.page_number, "text": chunk.text[:240]}
            for chunk in chunks[:3]
        ],
    }
