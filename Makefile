.PHONY: dev backend frontend test check-deps

dev:
	./scripts/start_dev.sh

backend:
	cd backend && .venv/bin/python -m uvicorn app.main:app --reload --host 0.0.0.0 --port $${BACKEND_PORT:-8787}

frontend:
	cd frontend && npm run dev -- --host 0.0.0.0 --port $${FRONTEND_PORT:-5173}

test:
	cd backend && .venv/bin/python -m pytest

check-deps:
	./scripts/check_deps.sh
