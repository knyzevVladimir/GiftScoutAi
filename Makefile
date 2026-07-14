.PHONY: help install dev lint test clean docker-up docker-down docker-logs migrate

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies using uv
	cd backend && uv sync

dev: ## Run development server with hot reload
	cd backend && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

lint: ## Run linters (ruff and mypy)
	cd backend && uv run ruff check app/
	cd backend && uv run ruff format --check app/
	cd backend && uv run mypy app/

lint-fix: ## Fix linting issues automatically
	cd backend && uv run ruff check --fix app/
	cd backend && uv run ruff format app/

test: ## Run tests
	cd backend && uv run pytest

test-cov: ## Run tests with coverage
	cd backend && uv run pytest --cov=app --cov-report=term-missing

clean: ## Clean cache and build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +

docker-up: ## Start Docker containers
	docker-compose up -d

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## Show Docker logs
	docker-compose logs -f

docker-build: ## Build Docker containers
	docker-compose build

migrate: ## Run database migrations
	cd backend && uv run alembic upgrade head

migrate-create: ## Create new migration (usage: make migrate-create NAME=migration_name)
	cd backend && uv run alembic revision --autogenerate -m $(NAME)

migrate-downgrade: ## Downgrade database by one revision
	cd backend && uv run alembic downgrade -1

format: ## Format code with ruff
	cd backend && uv run ruff format app/
