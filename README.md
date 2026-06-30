# ScanCar

Multilingual vehicle dossier and AI-ready sales assistant for a Mercedes-Benz V-Class.

## Local Development

Terminal 1, backend:

```bash
cd backend
python3 scripts/export_data.py
python3 scripts/run_backend.py --port 8787
```

Terminal 2, frontend:

```bash
cd frontend
python3 -m http.server 5173
```

Open:

```text
http://127.0.0.1:5173/
```

Print view:

```text
http://127.0.0.1:5173/print.html
```

## Tests

From the repository root:

```bash
python3 -m pytest backend/tests frontend/tests
```
