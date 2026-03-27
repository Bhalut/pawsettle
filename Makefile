BACKEND_PYTHON = backend/.venv/bin/python
BACKEND_RUFF   = backend/.venv/bin/ruff

.PHONY: help build dev test test-backend test-frontend lint lint-backend lint-frontend \
        format format-backend format-frontend migrate makemigrations superuser seed-demo clean

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Infrastructure ──────────────────────────────────────────────

build: ## Build docker containers
	docker compose build

dev: ## Run development environment
	docker compose up

# ── Testing (local, no Docker required) ─────────────────────────

test: test-backend test-frontend ## Run all tests

test-backend: ## Run backend tests
	cd backend && ALLOW_SQLITE_FALLBACK=1 $(CURDIR)/$(BACKEND_PYTHON) manage.py test -v 1

test-frontend: ## Run frontend tests
	cd frontend && pnpm test

# ── Linting (local, no Docker required) ─────────────────────────

lint: lint-backend lint-frontend ## Run all linters

lint-backend: ## Run ruff check + format check
	$(BACKEND_RUFF) check backend/
	$(BACKEND_RUFF) format --check backend/

lint-frontend: ## Run eslint
	cd frontend && pnpm exec eslint . --ext .vue,.js,.jsx,.cjs,.mjs,.ts,.tsx

# ── Formatting (local, no Docker required) ──────────────────────

format: format-backend format-frontend ## Run all formatters

format-backend: ## Run ruff format
	$(BACKEND_RUFF) format backend/

format-frontend: ## Run prettier
	cd frontend && pnpm exec prettier --write "src/**/*.{ts,vue,css}"

# ── Database (Docker) ───────────────────────────────────────────

migrate: ## Run django migrations
	docker compose exec backend python manage.py migrate

makemigrations: ## Create django migrations
	docker compose exec backend python manage.py makemigrations

# ── Utilities (Docker) ──────────────────────────────────────────

superuser: ## Create a django superuser
	docker compose exec backend python manage.py createsuperuser

seed-demo: ## Load deterministic demo data
	docker compose exec backend python manage.py seed_demo

# ── Cleanup ─────────────────────────────────────────────────────

clean: ## Remove caches and docker volumes
	docker compose down -v
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
