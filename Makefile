# Makefile for PCMS Docker Compose Build Management

# Load environment variables
ifneq (,$(wildcard .env))
    include .env
    export
endif

# Default values
DOCKER_COMPOSE := docker compose
DOCKER_COMPOSE_FILE := docker-compose.improved.yml
DOCKER_COMPOSE_DEV_FILE := docker-compose.dev.improved.yml
DOCKER_COMPOSE_PROD_FILE := docker-compose.prod.yml
DOCKER_BUILDKIT := 1
COMPOSE_DOCKER_CLI_BUILD := 1
BUILDKIT_PROGRESS := plain

# Export build variables
export DOCKER_BUILDKIT COMPOSE_DOCKER_CLI_BUILD BUILDKIT_PROGRESS

# Colors for output
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

.PHONY: help
help: ## Show this help message
	@echo '${GREEN}PCMS Docker Compose Build Management${NC}'
	@echo ''
	@echo 'Usage:'
	@echo '  ${YELLOW}make${NC} ${GREEN}<target>${NC}'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  ${YELLOW}%-20s${NC} %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.PHONY: env
env: ## Create .env file from example
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "${GREEN}Created .env file from .env.example${NC}"; \
		echo "${YELLOW}Please update the values in .env${NC}"; \
	else \
		echo "${YELLOW}.env file already exists${NC}"; \
	fi

.PHONY: build
build: ## Build all services with caching
	@echo "${GREEN}Building all services with BuildKit...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) build --parallel

.PHONY: build-dev
build-dev: ## Build development environment
	@echo "${GREEN}Building development environment...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) build --parallel

.PHONY: build-no-cache
build-no-cache: ## Build all services without cache
	@echo "${GREEN}Building all services without cache...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) build --no-cache --parallel

.PHONY: build-frontend
build-frontend: ## Build only frontend service
	@echo "${GREEN}Building frontend service...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) build frontend

.PHONY: build-backend
build-backend: ## Build only backend service
	@echo "${GREEN}Building backend service...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) build backend

.PHONY: up
up: ## Start all services in production mode
	@echo "${GREEN}Starting production services...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) up -d

.PHONY: up-dev
up-dev: ## Start all services in development mode
	@echo "${GREEN}Starting development services...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) up -d

.PHONY: up-dev-tools
up-dev-tools: ## Start development with additional tools (mailhog, redis)
	@echo "${GREEN}Starting development with tools...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) --profile dev-tools up -d

.PHONY: down
down: ## Stop all services
	@echo "${YELLOW}Stopping all services...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) down

.PHONY: down-volumes
down-volumes: ## Stop all services and remove volumes
	@echo "${RED}Stopping all services and removing volumes...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) down -v

.PHONY: logs
logs: ## Show logs for all services
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) logs -f

.PHONY: logs-frontend
logs-frontend: ## Show frontend logs
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) logs -f frontend

.PHONY: logs-backend
logs-backend: ## Show backend logs
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) logs -f backend

.PHONY: ps
ps: ## Show running services
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) ps

.PHONY: shell-frontend
shell-frontend: ## Open shell in frontend container
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec frontend sh

.PHONY: shell-backend
shell-backend: ## Open shell in backend container
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend bash

.PHONY: shell-db
shell-db: ## Open PostgreSQL shell
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec db psql -U $(POSTGRES_USER) -d $(POSTGRES_DB)

.PHONY: migrate
migrate: ## Run Django migrations
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend python manage.py migrate

.PHONY: makemigrations
makemigrations: ## Create Django migrations
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend python manage.py makemigrations

.PHONY: collectstatic
collectstatic: ## Collect static files
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend python manage.py collectstatic --noinput

.PHONY: createsuperuser
createsuperuser: ## Create Django superuser
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend python manage.py createsuperuser

.PHONY: test
test: ## Run tests
	@echo "${GREEN}Running backend tests...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend python manage.py test
	@echo "${GREEN}Running frontend tests...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec frontend npm test

.PHONY: lint
lint: ## Run linters
	@echo "${GREEN}Running backend linting...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec backend flake8 .
	@echo "${GREEN}Running frontend linting...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec frontend npm run lint

.PHONY: clean
clean: ## Clean build artifacts and caches
	@echo "${YELLOW}Cleaning build artifacts...${NC}"
	docker system prune -f
	docker builder prune -f

.PHONY: clean-all
clean-all: ## Deep clean including volumes
	@echo "${RED}Deep cleaning Docker resources...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) -f $(DOCKER_COMPOSE_DEV_FILE) down -v --rmi all
	docker system prune -af --volumes

.PHONY: backup-db
backup-db: ## Backup database
	@echo "${GREEN}Backing up database...${NC}"
	@mkdir -p ./backups
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec -T db pg_dump -U $(POSTGRES_USER) $(POSTGRES_DB) | gzip > ./backups/backup_$$(date +%Y%m%d_%H%M%S).sql.gz
	@echo "${GREEN}Database backed up to ./backups/${NC}"

.PHONY: restore-db
restore-db: ## Restore database from latest backup
	@echo "${GREEN}Restoring database from latest backup...${NC}"
	@LATEST_BACKUP=$$(ls -t ./backups/*.sql.gz | head -1); \
	if [ -z "$$LATEST_BACKUP" ]; then \
		echo "${RED}No backup found in ./backups/${NC}"; \
	else \
		echo "${YELLOW}Restoring from $$LATEST_BACKUP${NC}"; \
		gunzip -c $$LATEST_BACKUP | $(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) exec -T db psql -U $(POSTGRES_USER) $(POSTGRES_DB); \
		echo "${GREEN}Database restored${NC}"; \
	fi

.PHONY: push-images
push-images: ## Push images to registry
	@echo "${GREEN}Pushing images to registry...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) push

.PHONY: pull-images
pull-images: ## Pull latest images from registry
	@echo "${GREEN}Pulling latest images...${NC}"
	$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) pull

.PHONY: healthcheck
healthcheck: ## Check health of all services
	@echo "${GREEN}Checking service health...${NC}"
	@$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) ps --format json | \
		jq -r '.[] | "\(.Service): \(.Health)"' || \
		$(DOCKER_COMPOSE) -f $(DOCKER_COMPOSE_FILE) ps

.PHONY: monitor
monitor: ## Monitor resource usage
	@echo "${GREEN}Monitoring container resources...${NC}"
	docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"