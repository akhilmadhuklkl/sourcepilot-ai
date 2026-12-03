import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class PageText:
    page_number: int
    text: str


@dataclass(frozen=True)
class TextChunk:
    chunk_index: int
    page_number: int
    text: str
    word_count: int


def extract_pages(pdf_bytes: bytes) -> list[PageText]:
    import fitz

    document = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages: list[PageText] = []
    try:
        for index, page in enumerate(document):
            cleaned = re.sub(r"\s+", " ", page.get_text()).strip()
            pages.append(PageText(page_number=index + 1, text=cleaned))
    finally:
        document.close()
    return pages


def chunk_pages(pages: list[PageText], chunk_size: int = 300, overlap: int = 50) -> list[TextChunk]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be smaller than chunk_size")

    chunks: list[TextChunk] = []
    for page in pages:
        words = page.text.split()
        if not words:
            continue
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_words = words[start:end]
            chunks.append(TextChunk(len(chunks), page.page_number, " ".join(chunk_words), len(chunk_words)))
            if end == len(words):
                break
            start = end - overlap
    return chunks


def save_manifest(path: Path, pages: list[PageText], chunks: list[TextChunk]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"pages": [asdict(page) for page in pages], "chunks": [asdict(chunk) for chunk in chunks]}, indent=2),
        encoding="utf-8",
    )
