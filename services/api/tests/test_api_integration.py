from pathlib import Path

from fastapi.testclient import TestClient

from sourcepilot_api import main


def test_health_and_readiness() -> None:
    client = TestClient(main.app)
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/ready").json()["status"] == "ready"


def test_metrics_endpoint_returns_request_counters() -> None:
    result = TestClient(main.app).get("/metrics")
    assert result.status_code == 200
    assert "total_requests" in result.json()
    assert "requests" in result.json()


def test_system_status_contract(monkeypatch) -> None:
    monkeypatch.setattr(main, "system_status", lambda: {"ok": True, "checks": {"gemini": {"ok": True}, "qdrant": {"ok": True}, "pdf_extraction": {"ok": True}}})
    result = TestClient(main.app).get("/system/status")
    assert result.status_code == 200
    assert result.json()["ok"] is True
    assert set(result.json()["checks"]) == {"gemini", "qdrant", "pdf_extraction"}


def test_delete_document_returns_not_found_safely(monkeypatch, tmp_path: Path) -> None:
    class FakeStore:
        def delete_document(self, document_id: str) -> None:
            return None

    monkeypatch.setattr(main, "get_vector_store", lambda: FakeStore())
    monkeypatch.setattr(main, "DOCUMENTS_FILE", tmp_path / "documents.json")
    result = TestClient(main.app).delete("/documents/missing-document")
    assert result.status_code == 404


def test_delete_document_removes_json_record_and_files(monkeypatch, tmp_path: Path) -> None:
    class FakeStore:
        def delete_document(self, document_id: str) -> None:
            return None

    document_id = "document-to-delete"
    documents_file = tmp_path / "documents.json"
    upload_dir = tmp_path / "uploads"
    index_dir = tmp_path / "index"
    upload_dir.mkdir()
    index_dir.mkdir()
    (upload_dir / f"{document_id}.pdf").write_bytes(b"pdf")
    (index_dir / f"{document_id}.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(main, "get_vector_store", lambda: FakeStore())
    monkeypatch.setattr(main, "DOCUMENTS_FILE", documents_file)
    monkeypatch.setattr(main, "UPLOAD_DIR", upload_dir)
    monkeypatch.setattr(main, "INDEX_DIR", index_dir)
    main.write_documents([{"id": document_id, "workspace_id": "local-workspace", "filename": "delete.pdf"}])
    result = TestClient(main.app).delete(f"/documents/{document_id}")
    assert result.status_code == 200
    assert not (upload_dir / f"{document_id}.pdf").exists()
    assert not (index_dir / f"{document_id}.json").exists()
    assert main.read_documents() == []


def test_delete_document_respects_workspace_isolation(monkeypatch, tmp_path: Path) -> None:
    class FakeStore:
        def delete_document(self, document_id: str) -> None:
            return None

    monkeypatch.setattr(main, "get_vector_store", lambda: FakeStore())
    monkeypatch.setattr(main, "DOCUMENTS_FILE", tmp_path / "documents.json")
    main.write_documents([{"id": "private-doc", "workspace_id": "workspace-a", "filename": "private.pdf"}])
    result = TestClient(main.app).delete("/documents/private-doc", headers={"X-Workspace-ID": "workspace-b"})
    assert result.status_code == 404
    assert main.read_documents()[0]["id"] == "private-doc"


def test_register_login_and_current_user(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(main, "USERS_FILE", tmp_path / "users.json")
    client = TestClient(main.app)
    credentials = {"email": "integration@example.com", "password": "strong-password"}
    registered = client.post("/auth/register", json=credentials)
    assert registered.status_code == 200
    token = registered.json()["access_token"]
    current = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert current.json()["email"] == credentials["email"]
    logged_in = client.post("/auth/login", json=credentials)
    assert logged_in.status_code == 200


def test_login_rejects_wrong_password(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(main, "USERS_FILE", tmp_path / "users.json")
    client = TestClient(main.app)
    credentials = {"email": "secure@example.com", "password": "strong-password"}
    assert client.post("/auth/register", json=credentials).status_code == 200
    rejected = client.post("/auth/login", json={"email": credentials["email"], "password": "wrong-password"})
    assert rejected.status_code == 401
    assert "Invalid email or password" in rejected.json()["detail"]


def test_workspace_document_listing_is_isolated(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(main, "DOCUMENTS_FILE", tmp_path / "documents.json")
    main.write_documents([
        {"id": "a", "workspace_id": "alpha", "filename": "a.pdf"},
        {"id": "b", "workspace_id": "beta", "filename": "b.pdf"},
    ])
    client = TestClient(main.app)
    result = client.get("/documents", headers={"X-Workspace-ID": "alpha"})
    assert [item["id"] for item in result.json()["documents"]] == ["a"]


def test_evaluation_endpoint() -> None:
    client = TestClient(main.app)
    result = client.post("/evaluation/score", json={"cases": [{"question": "leave?", "expected_keywords": ["18 days"], "expected_page": 4, "answer": "18 days", "evidence": [{"page_number": 4}]}]})
    assert result.json()["summary"]["hit_at_3"] == 1.0


def test_upload_rejects_non_pdf_signature() -> None:
    client = TestClient(main.app)
    result = client.post(
        "/documents/upload",
        files={"file": ("notes.pdf", b"not a pdf", "application/pdf")},
    )
    assert result.status_code == 415
    assert "valid PDF" in result.json()["detail"]


def test_upload_rejects_non_pdf_mime_type() -> None:
    client = TestClient(main.app)
    result = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"text", "text/plain")},
    )
    assert result.status_code == 415
    assert "Only PDF" in result.json()["detail"]


def test_upload_rejects_files_over_50_mb() -> None:
    client = TestClient(main.app)
    oversized = b"%PDF-1.7" + (b"x" * (50 * 1024 * 1024 + 1))
    result = client.post(
        "/documents/upload",
        files={"file": ("large.pdf", oversized, "application/pdf")},
    )
    assert result.status_code == 413
    assert "50 MB" in result.json()["detail"]


def test_upload_rejects_malformed_pdf() -> None:
    client = TestClient(main.app)
    result = client.post(
        "/documents/upload",
        files={"file": ("broken.pdf", b"%PDF-1.7\nnot a real document", "application/pdf")},
    )
    assert result.status_code == 422
    assert "could not be read" in result.json()["detail"]


def test_answer_endpoint_returns_grounding_contract(monkeypatch) -> None:
    class FakeStore:
        def search(self, question: str, limit: int) -> list[dict]:
            assert question == "What is the policy?"
            assert limit == 3
            return [{"filename": "policy.pdf", "page_number": 2, "text": "The policy is clear.", "score": 0.9}]

    monkeypatch.setattr(main, "get_vector_store", lambda: FakeStore())
    monkeypatch.setattr(main, "generate_answer", lambda question, evidence: {"answer": "The policy is clear.", "grounded": True, "citations": [{"filename": "policy.pdf", "page_number": 2}], "mode": "llm"})
    result = TestClient(main.app).post("/answer", json={"question": "What is the policy?", "limit": 3})
    assert result.status_code == 200
    payload = result.json()
    assert payload["answer"] == "The policy is clear."
    assert payload["grounded"] is True
    assert payload["mode"] == "llm"
    assert isinstance(payload["latency_ms"], float)
    assert payload["latency_ms"] >= 0
    assert payload["citations"][0]["page_number"] == 2
    assert payload["evidence"][0]["filename"] == "policy.pdf"


def test_answer_endpoint_preserves_refusal_contract(monkeypatch) -> None:
    class EmptyStore:
        def search(self, question: str, limit: int) -> list[dict]:
            return []

    monkeypatch.setattr(main, "get_vector_store", lambda: EmptyStore())
    monkeypatch.setattr(main, "generate_answer", lambda question, evidence: {"answer": "I don't know based on the uploaded documents.", "grounded": False, "citations": [], "mode": "refusal"})
    result = TestClient(main.app).post("/answer", json={"question": "What is unrelated?", "limit": 3})
    assert result.status_code == 200
    payload = result.json()
    assert payload["grounded"] is False
    assert payload["citations"] == []
    assert payload["mode"] == "refusal"
