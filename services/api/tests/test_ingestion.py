from io import BytesIO

from pypdf import PdfWriter

from sourcepilot_api.ingestion import PageText, chunk_pages, extract_pages


def test_chunking_preserves_page_metadata_and_overlap() -> None:
    pages = [PageText(page_number=4, text="one two three four five six seven eight")]
    chunks = chunk_pages(pages, chunk_size=5, overlap=2)

    assert chunks[0].page_number == 4
    assert chunks[0].text == "one two three four five"
    assert chunks[1].text.startswith("four five")


def test_empty_pages_are_skipped() -> None:
    assert chunk_pages([PageText(page_number=1, text="")]) == []


def test_real_pdf_extraction_works_without_native_dll() -> None:
    output = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.write(output)
    pages = extract_pages(output.getvalue())
    assert len(pages) == 1
