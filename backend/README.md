# ScanCar Backend

This folder holds the Python source of truth for the vehicle and document pipeline.

Planned responsibilities:

- canonical vehicle schema
- PDF metadata and text extraction
- document chunking for RAG
- FastAPI endpoints later

The current implementation focuses on the source-of-truth layer so the frontend can render from validated data instead of hardcoded strings.

## Commands

From this folder:

```bash
python3 scripts/export_data.py
python3 scripts/run_backend.py --port 8787
```
