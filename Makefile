.PHONY: install dev lint format typecheck test run docker-build docker-run clean

install:
	poetry install
	poetry run pre-commit install
	@echo "✅ All dependencies installed + pre-commit hooks set up"

dev:
	poetry run uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

lint:
	poetry run ruff check .

format:
	poetry run ruff check . --fix
	poetry run ruff format .

typecheck:
	poetry run mypy api/ data/

check: lint typecheck
	@echo "✅ All checks passed"

test:
	poetry run pytest tests/ -v

docker-build:
	docker build -t nifty50-api .

docker-run:
	docker run -p 8000:8000 \
		-v $(PWD)/data:/app/data \
		--env-file .env \
		nifty50-api

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleaned"