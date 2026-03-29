# =========================
# Variables
# =========================
APP=app
PYTHON=python
UVICORN=uvicorn
DOCKER_COMPOSE=docker compose

# =========================
# Development
# =========================
.PHONY: dev
dev:
	$(UVICORN) $(APP).main:app --reload --host 0.0.0.0 --port 8000

# =========================
# Testing
# =========================
.PHONY: test
test:
	pytest

.PHONY: test-cov
test-cov:
	pytest --cov=$(APP) --cov-report=term-missing --cov-report=html

# =========================
# Linting & Formatting
# =========================
.PHONY: lint
lint:
	ruff check .
	black --check .

.PHONY: format
format:
	ruff check . --fix
	black .

# =========================
# Database
# =========================
.PHONY: migrate
migrate:
	alembic upgrade head

.PHONY: migrations
migrations:
	alembic revision --autogenerate -m "auto migration"

# =========================
# Docker
# =========================
.PHONY: docker-up
docker-up:
	$(DOCKER_COMPOSE) up -d --build

.PHONY: docker-down
docker-down:
	$(DOCKER_COMPOSE) down
