import os
from io import BytesIO

import httpx
from pypdf import PdfWriter


def check_gemini() -> dict[str, str | bool]:
    configured = bool(os.getenv("GEMINI_API_KEY"))
    return {"ok": configured, "status": "configured" if configured else "missing GEMINI_API_KEY"}


def check_qdrant() -> dict[str, str | bool]:
    url = os.getenv("QDRANT_URL", "http://localhost:6333").rstrip("/")
    try:
        response = httpx.get(f"{url}/", timeout=3)
        response.raise_for_status()
        return {"ok": True, "status": "reachable", "url": url}
    except Exception as error:  # noqa: BLE001
        return {"ok": False, "status": str(error), "url": url}


def check_pdf_extraction() -> dict[str, str | bool]:
    try:
        from pypdf import PdfReader

        output = BytesIO()
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        writer.write(output)
        page_count = len(PdfReader(BytesIO(output.getvalue())).pages)
        return {"ok": page_count == 1, "status": "pypdf extraction ready"}
    except Exception as error:  # noqa: BLE001
        return {"ok": False, "status": str(error)}


def system_status() -> dict:
    checks = {"gemini": check_gemini(), "qdrant": check_qdrant(), "pdf_extraction": check_pdf_extraction()}
    return {"ok": all(item["ok"] for item in checks.values()), "checks": checks}
