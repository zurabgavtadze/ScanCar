.PHONY: export backend frontend test

export:
	cd backend && python3 scripts/export_data.py

backend:
	cd backend && python3 scripts/run_backend.py --port 8787

frontend:
	cd frontend && python3 -m http.server 5173

test:
	python3 -m pytest backend/tests frontend/tests
