# SaaS API - Docker Management

.PHONY: help build up down logs clean dev-up dev-down restart

help: ## Show this help message
	@echo "Available commands:"
	@awk 'BEGIN {FS = ":.*##"; printf "\033[36m\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Development

dev-up: ## Start development services (PostgreSQL, Redis, Flower)
	docker-compose -f docker-compose.dev.yml up -d

dev-down: ## Stop development services
	docker-compose -f docker-compose.dev.yml down

dev-logs: ## View development services logs
	docker-compose -f docker-compose.dev.yml logs -f

##@ Production

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## View logs from all services
	docker-compose logs -f

restart: ## Restart all services
	docker-compose down && docker-compose up -d

##@ Database

db-migrate: ## Run database migrations
	docker-compose exec web alembic upgrade head

db-revision: ## Create a new migration
	docker-compose exec web alembic revision --autogenerate -m "$(MESSAGE)"

##@ Maintenance

clean: ## Remove all containers, networks, and volumes
	docker-compose down -v --remove-orphans
	docker system prune -f

clean-dev: ## Remove development containers, networks, and volumes
	docker-compose -f docker-compose.dev.yml down -v --remove-orphans

##@ Monitoring

flower: ## Open Flower monitoring dashboard
	@echo "Opening Flower dashboard at http://localhost:5555"
	@python -c "import webbrowser; webbrowser.open('http://localhost:5555')"

status: ## Show status of all services
	docker-compose ps

##@ Local Development

install: ## Install Python dependencies locally
	pip install -r requirements.txt

run-local: ## Run FastAPI locally (requires dev services)
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

worker-local: ## Run Celery worker locally (requires dev services)
	celery -A app.core.celery_worker worker --loglevel=info

beat-local: ## Run Celery beat locally (requires dev services)
	celery -A app.core.celery_worker beat --loglevel=info
