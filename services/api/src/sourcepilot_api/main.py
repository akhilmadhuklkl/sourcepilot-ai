import json
import logging
import os
import time
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from sourcepilot_api.answering import generate_answer
from sourcepilot_api.auth import (
    create_access_token,
    decode_access_token,
    decode_supabase_access_token,
    hash_password,
    verify_password,
)
from sourcepilot_api.database import SessionLocal, create_tables
from sourcepilot_api.diagnostics import system_status
from sourcepilot_api.evaluation import EvaluationCase, score_case, summarize_scores
from sourcepilot_api.ingestion import TextChunk, chunk_pages, extract_pages, save_manifest
from sourcepilot_api.observability import metrics, observe_request, record_model_usage
from sourcepilot_api.repositories import ConversationRepository, DocumentRepository, UserRepository
from sourcepilot_api.security import allow_request, is_pdf_signature, safe_filename
from sourcepilot_api.vector_store import VectorStore

MAX_FILE_SIZE = 50 * 1024 * 1024
UPLOAD_DIR = Path("data/uploads")
INDEX_DIR = Path("data/index")
DOCUMENTS_FILE = Path("data/documents.json")
CONVERSATIONS_FILE = Path("data/conversations.json")
USERS_FILE = Path("data/users.json")
DEFAULT_WORKSPACE = "local-workspace"
logger = logging.getLogger("sourcepilot.api")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="SourcePilot AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.middleware("http")(observe_request)
vector_store: VectorStore | None = None


def get_vector_store() -> VectorStore:
    global vector_store
    if vector_store is None:
        vector_store = VectorStore()
    return vector_store


def database_enabled() -> bool:
    return os.getenv("PERSISTENCE_MODE", "json").lower() == "sqlalchemy"


def validate_runtime_config() -> None:
    if os.getenv("APP_ENV", "development").lower() != "production":
        return
    if not database_enabled():
        raise RuntimeError("Production requires PERSISTENCE_MODE=sqlalchemy.")
    if os.getenv("AUTH_REQUIRED", "false").lower() != "true":
        raise RuntimeError("Production requires AUTH_REQUIRED=true.")
    if not os.getenv("JWT_SECRET") or os.getenv("JWT_SECRET") == "local-development-secret-change-me":
        raise RuntimeError("Production requires a non-default JWT_SECRET.")


def read_documents() -> list[dict]:
    if not DOCUMENTS_FILE.exists():
        return []
    return json.loads(DOCUMENTS_FILE.read_text(encoding="utf-8"))


def write_documents(documents: list[dict]) -> None:
    DOCUMENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    DOCUMENTS_FILE.write_text(json.dumps(documents, indent=2), encoding="utf-8")


def read_conversations() -> list[dict]:
    if not CONVERSATIONS_FILE.exists():
        return []
    return json.loads(CONVERSATIONS_FILE.read_text(encoding="utf-8"))


def write_conversations(conversations: list[dict]) -> None:
    CONVERSATIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONVERSATIONS_FILE.write_text(json.dumps(conversations, indent=2), encoding="utf-8")


class IndexRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=255)


class SearchRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=5, ge=1, le=20)


class AnswerRequest(SearchRequest):
    conversation_id: str | None = None


class EvaluationRequest(BaseModel):
    cases: list[dict] = Field(default_factory=list)


class AuthRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


def read_users() -> list[dict]:
    if not USERS_FILE.exists():
        return []
    return json.loads(USERS_FILE.read_text(encoding="utf-8"))


def write_users(users: list[dict]) -> None:
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bearer token required.")
    try:
        token = authorization.removeprefix("Bearer ").strip()
        if os.getenv("SUPABASE_URL"):
            try:
                return decode_supabase_access_token(token)
            except Exception as supabase_error:
                logger.debug("supabase_token_verification_failed", exc_info=supabase_error)
        return decode_access_token(token)
    except Exception as error:
        raise HTTPException(status_code=401, detail="Invalid or expired token.") from error


def require_user(authorization: str | None = Header(default=None)) -> dict:
    if os.getenv("AUTH_REQUIRED", "false").lower() != "true":
        return {"sub": "local-user", "email": "local@example.com"}
    return current_user(authorization)


def workspace_from_header(x_workspace_id: str | None) -> str:
    return x_workspace_id.strip() if x_workspace_id and x_workspace_id.strip() else DEFAULT_WORKSPACE


@app.get("/health")
def health() -> dict[str, str]:
    validate_runtime_config()
    return {"status": "ok", "service": "sourcepilot-api"}


@app.get("/ready")
def readiness() -> dict[str, str]:
    validate_runtime_config()
    if database_enabled():
        create_tables()
    return {"status": "ready", "persistence": "sqlalchemy" if database_enabled() else "json"}


@app.get("/system/status")
def system_status_endpoint() -> dict:
    return system_status()


@app.get("/metrics")
def application_metrics() -> dict:
    return metrics()


@app.get("/conversations")
def list_conversations(user: dict = Depends(require_user)) -> dict:  # noqa: B008
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            conversations = ConversationRepository(session).list_for_workspace(DEFAULT_WORKSPACE)
        return {"conversations": [{"id": item.id, "title": item.title, "updated_at": item.updated_at.isoformat(), "message_count": len(item.messages)} for item in conversations]}
    return {"conversations": [{key: item[key] for key in ("id", "title", "updated_at", "message_count")} for item in read_conversations()]}


@app.post("/auth/register")
def register(request: AuthRequest) -> dict:
    email = request.email.lower().strip()
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            repository = UserRepository(session)
            if repository.find_by_email(email):
                raise HTTPException(status_code=409, detail="An account with this email already exists.")
            user = repository.create(email, hash_password(request.password))
        return {"access_token": create_access_token(user.id, email), "token_type": "bearer"}
    users = read_users()
    if any(user["email"] == email for user in users):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = {"id": str(uuid4()), "email": email, "password_hash": hash_password(request.password)}
    write_users([user, *users])
    return {"access_token": create_access_token(user["id"], email), "token_type": "bearer"}


@app.post("/auth/login")
def login(request: AuthRequest) -> dict:
    email = request.email.lower().strip()
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            user = UserRepository(session).find_by_email(email)
        if not user or not verify_password(request.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid email or password.")
        return {"access_token": create_access_token(user.id, email), "token_type": "bearer"}
    user = next((item for item in read_users() if item["email"] == email), None)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    return {"access_token": create_access_token(user["id"], email), "token_type": "bearer"}


@app.get("/auth/me")
def me(user: dict = Depends(current_user)) -> dict:  # noqa: B008
    return {"id": user["sub"], "email": user["email"]}


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), x_workspace_id: str | None = Header(default=None), user: dict = Depends(require_user)) -> dict:  # noqa: B008
    if not allow_request(user["sub"]):
        raise HTTPException(status_code=429, detail="Upload rate limit exceeded.")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported.")

    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="PDF must be smaller than 50 MB.")
    if not is_pdf_signature(content):
        raise HTTPException(status_code=415, detail="The uploaded file is not a valid PDF.")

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

    filename = safe_filename(file.filename or "untitled.pdf")
    workspace_id = workspace_from_header(x_workspace_id)
    document = {
        "id": document_id,
        "workspace_id": workspace_id,
        "filename": filename,
        "status": "ready",
        "page_count": len(pages),
        "chunk_count": len(chunks),
    }
    try:
        document["chunk_count"] = get_vector_store().index_chunks(document_id, filename, chunks)
        document["status"] = "indexed"
    except Exception:  # noqa: BLE001
        document["status"] = "ready"
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            DocumentRepository(session).create(workspace_id, filename, len(pages), document["chunk_count"], document["status"], document_id=document_id)
    else:
        write_documents([document, *read_documents()])

    return {
        "id": document_id,
        "filename": filename,
        "status": document["status"],
        "page_count": len(pages),
        "pages": pages,
        "chunk_count": len(chunks),
        "chunk_preview": [
            {"page_number": chunk.page_number, "text": chunk.text[:240]}
            for chunk in chunks[:3]
        ],
    }


@app.get("/documents")
def list_documents(x_workspace_id: str | None = Header(default=None), user: dict = Depends(require_user)) -> dict:  # noqa: B008
    workspace_id = workspace_from_header(x_workspace_id)
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            documents = DocumentRepository(session).list_for_workspace(workspace_id)
        return {"documents": [{"id": item.id, "workspace_id": item.workspace_id, "filename": item.filename, "status": item.status, "page_count": item.page_count, "chunk_count": item.chunk_count} for item in documents]}
    return {"documents": [doc for doc in read_documents() if doc.get("workspace_id", DEFAULT_WORKSPACE) == workspace_id]}


@app.get("/documents/{document_id}/file")
def document_file(document_id: str, user: dict = Depends(require_user)) -> FileResponse:  # noqa: B008
    path = UPLOAD_DIR / f"{document_id}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Document not found.")
    return FileResponse(path, media_type="application/pdf")


@app.delete("/documents/{document_id}")
def delete_document(document_id: str, x_workspace_id: str | None = Header(default=None), user: dict = Depends(require_user)) -> dict:  # noqa: B008
    workspace_id = workspace_from_header(x_workspace_id)
    documents = read_documents()
    if not database_enabled() and not any(doc.get("id") == document_id and doc.get("workspace_id", DEFAULT_WORKSPACE) == workspace_id for doc in documents):
        raise HTTPException(status_code=404, detail="Document not found.")
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            if not DocumentRepository(session).exists(document_id, workspace_id):
                raise HTTPException(status_code=404, detail="Document not found.")
    try:
        get_vector_store().delete_document(document_id)
    except Exception as error:
        logger.exception("document_vector_delete_failed")
        raise HTTPException(status_code=503, detail="Vector database is unavailable.") from error
    (UPLOAD_DIR / f"{document_id}.pdf").unlink(missing_ok=True)
    (INDEX_DIR / f"{document_id}.json").unlink(missing_ok=True)
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            deleted = DocumentRepository(session).delete(document_id, workspace_id)
    else:
        deleted = True
        write_documents([doc for doc in documents if doc.get("id") != document_id])
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"document_id": document_id, "status": "deleted"}


@app.post("/documents/{document_id}/index")
def index_document(document_id: str, request: IndexRequest, user: dict = Depends(require_user)) -> dict:  # noqa: B008
    manifest_path = INDEX_DIR / f"{document_id}.json"
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail="Document not found.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    chunks = [TextChunk(**chunk) for chunk in manifest["chunks"]]
    try:
        indexed = get_vector_store().index_chunks(document_id, request.filename, chunks)
    except Exception as error:
        raise HTTPException(status_code=503, detail="Vector database is unavailable.") from error
    return {"document_id": document_id, "status": "indexed", "chunk_count": indexed}


@app.post("/search")
def search_documents(request: SearchRequest, user: dict = Depends(require_user)) -> dict:  # noqa: B008
    try:
        results = get_vector_store().search(request.question, request.limit)
    except Exception as error:
        logger.exception("document_search_failed")
        raise HTTPException(status_code=503, detail="Vector database is unavailable.") from error
    return {"question": request.question, "results": results}


@app.post("/answer")
def answer_question(request: AnswerRequest, user: dict = Depends(require_user)) -> dict:  # noqa: B008
    started_at = time.perf_counter()
    try:
        evidence = get_vector_store().search(request.question, request.limit)
    except Exception as error:
        logger.exception("answer_search_failed")
        raise HTTPException(status_code=503, detail="Vector database is unavailable.") from error
    result = {"question": request.question, **generate_answer(request.question, evidence), "evidence": evidence}
    record_model_usage(result.get("usage", {}))
    result["latency_ms"] = round((time.perf_counter() - started_at) * 1000, 2)
    logger.info("answer_completed mode=%s evidence_count=%d latency_ms=%.2f", result.get("mode", "unknown"), len(evidence), result["latency_ms"])
    if database_enabled():
        create_tables()
        with SessionLocal() as session:
            repository = ConversationRepository(session)
            conversation = next((item for item in repository.list_for_workspace(DEFAULT_WORKSPACE) if item.id == request.conversation_id), None) if request.conversation_id else None
            if conversation is None:
                conversation = repository.create(DEFAULT_WORKSPACE, request.question[:60])
            repository.add_message(conversation, request.question, result["answer"])
        result["conversation_id"] = conversation.id
        return result
    conversations = read_conversations()
    conversation_id = request.conversation_id or str(uuid4())
    conversation = next((item for item in conversations if item["id"] == conversation_id), None)
    if conversation is None:
        conversation = {"id": conversation_id, "title": request.question[:60], "updated_at": str(uuid4()), "message_count": 0, "messages": []}
        conversations.insert(0, conversation)
    conversation["messages"].append(result)
    conversation["message_count"] = len(conversation["messages"])
    conversation["updated_at"] = str(uuid4())
    write_conversations(conversations)
    result["conversation_id"] = conversation_id
    return result


@app.post("/evaluation/score")
def score_evaluation(request: EvaluationRequest) -> dict:
    scores = []
    for item in request.cases:
        case = EvaluationCase(item["question"], tuple(item.get("expected_keywords", [])), item.get("expected_page"))
        scores.append(score_case(case, item.get("answer", ""), item.get("evidence", [])))
    return {"summary": summarize_scores(scores), "scores": scores}
