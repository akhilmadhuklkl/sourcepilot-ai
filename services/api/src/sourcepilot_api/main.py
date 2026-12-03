from pathlib import Path
from uuid import uuid4

import fitz
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

MAX_FILE_SIZE = 50 * 1024 * 1024
UPLOAD_DIR = Path("data/uploads")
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
        pdf = fitz.open(stream=content, filetype="pdf")
        pages = [
            {"page_number": index + 1, "character_count": len(page.get_text())}
            for index, page in enumerate(pdf)
        ]
        pdf.close()
    except Exception as error:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="The PDF could not be read.") from error

    return {
        "id": document_id,
        "filename": file.filename or "untitled.pdf",
        "status": "ready",
        "page_count": len(pages),
        "pages": pages,
    }
