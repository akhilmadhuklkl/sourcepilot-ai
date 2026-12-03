import re
import time
from collections import defaultdict, deque
from pathlib import PurePath

MAX_REQUESTS_PER_MINUTE = 30
_requests: dict[str, deque[float]] = defaultdict(deque)


def safe_filename(filename: str) -> str:
    name = PurePath(filename).name
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)
    return name[:255] or "untitled.pdf"


def is_pdf_signature(content: bytes) -> bool:
    return content.startswith(b"%PDF-")


def allow_request(client_id: str, limit: int = MAX_REQUESTS_PER_MINUTE) -> bool:
    now = time.monotonic()
    window = _requests[client_id]
    while window and now - window[0] >= 60:
        window.popleft()
    if len(window) >= limit:
        return False
    window.append(now)
    return True


def sanitize_evidence(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()[:4000]
