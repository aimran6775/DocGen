.PHONY: dev build up down logs test clean migrate shell help

# Colors for terminal output
GREEN := \033[0;32m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "DocuFlow AI - Development Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# ===========================================
# DOCKER COMMANDS
# ===========================================

dev: ## Start development environment
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "$(GREEN)Development environment started!$(NC)"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend:  http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

down-v: ## Stop all services and remove volumes
	docker-compose down -v

logs: ## View logs from all services
	docker-compose logs -f

logs-api: ## View API logs only
	docker-compose logs -f api

logs-worker: ## View worker logs only
	docker-compose logs -f worker

restart: ## Restart all services
	docker-compose restart

# ===========================================
# DATABASE COMMANDS
# ===========================================

migrate: ## Run database migrations
	docker-compose exec api alembic upgrade head

migrate-create: ## Create a new migration (usage: make migrate-create name="migration_name")
	docker-compose exec api alembic revision --autogenerate -m "$(name)"

migrate-down: ## Rollback last migration
	docker-compose exec api alembic downgrade -1

db-shell: ## Open PostgreSQL shell
	docker-compose exec db psql -U docuflow -d docuflow

# ===========================================
# BACKEND COMMANDS
# ===========================================

api-shell: ## Open Python shell in API container
	docker-compose exec api python

api-bash: ## Open bash in API container
	docker-compose exec api bash

backend-install: ## Install backend dependencies locally
	cd backend && poetry install

backend-dev: ## Run backend locally (without Docker)
	cd backend && poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

backend-test: ## Run backend tests
	cd backend && poetry run pytest -v

backend-lint: ## Lint backend code
	cd backend && poetry run black . && poetry run isort . && poetry run flake8

backend-format: ## Format backend code
	cd backend && poetry run black . && poetry run isort .

# ===========================================
# FRONTEND COMMANDS
# ===========================================

frontend-install: ## Install frontend dependencies
	cd frontend && pnpm install

frontend-dev: ## Run frontend locally (without Docker)
	cd frontend && pnpm dev

frontend-build: ## Build frontend for production
	cd frontend && pnpm build

frontend-test: ## Run frontend tests
	cd frontend && pnpm test

frontend-lint: ## Lint frontend code
	cd frontend && pnpm lint

# ===========================================
# TESTING
# ===========================================

test: ## Run all tests
	@echo "Running backend tests..."
	cd backend && poetry run pytest -v
	@echo "Running frontend tests..."
	cd frontend && pnpm test

test-cov: ## Run tests with coverage
	cd backend && poetry run pytest --cov=app --cov-report=html

# ===========================================
# UTILITIES
# ===========================================

clean: ## Clean up generated files and caches
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf backend/htmlcov 2>/dev/null || true
	@echo "$(GREEN)Cleaned up!$(NC)"

setup: ## Initial setup - copy env files and install dependencies
	cp -n .env.example .env || true
	@echo "$(GREEN)Environment file created. Please update .env with your configuration.$(NC)"
	make build
	make up
	sleep 5
	make migrate
	@echo "$(GREEN)Setup complete!$(NC)"

status: ## Show status of all services
	docker-compose ps
