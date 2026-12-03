from sourcepilot_api.diagnostics import check_pdf_extraction


def test_pdf_diagnostic_passes() -> None:
    assert check_pdf_extraction()["ok"] is True
