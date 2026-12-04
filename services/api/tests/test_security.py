from sourcepilot_api.security import (
    allow_request,
    is_pdf_signature,
    safe_filename,
    sanitize_evidence,
)


def test_pdf_and_filename_validation() -> None:
    assert is_pdf_signature(b"%PDF-1.7 content")
    assert not is_pdf_signature(b"not a pdf")
    assert safe_filename("../../private report?.pdf") == "private_report_.pdf"


def test_evidence_is_bounded_and_normalized() -> None:
    assert sanitize_evidence("  hello\n world  ") == "hello world"


def test_request_rate_limit_is_enforced() -> None:
    client_id = "rate-limit-regression-test"
    assert allow_request(client_id, limit=2)
    assert allow_request(client_id, limit=2)
    assert not allow_request(client_id, limit=2)
