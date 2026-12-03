# SourcePilot API

Run locally with:

```bash
uv run uvicorn sourcepilot_api.main:app --reload --port 8001 --app-dir src
```

PDF text extraction uses pure-Python `pypdf`, so local ingestion does not require native PDF DLLs.
