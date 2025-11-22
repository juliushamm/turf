.PHONY: help setup start-localstack stop-localstack init-db start-api start-frontend test-api clean

help: ## Show this help message
	@echo "🗺️  Turf Runner - Territory Control System"
	@echo ""
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Complete setup - run this first!
	@chmod +x setup_territories.sh
	@./setup_territories.sh

start-localstack: ## Start LocalStack in background
	@echo "🚀 Starting LocalStack..."
	@docker-compose up -d
	@echo "⏳ Waiting for LocalStack to be ready..."
	@sleep 5
	@echo "✅ LocalStack is ready!"

stop-localstack: ## Stop LocalStack
	@echo "🛑 Stopping LocalStack..."
	@docker-compose down
	@echo "✅ LocalStack stopped"

init-db: ## Initialize database with territory data
	@echo "🗄️  Initializing database..."
	@cd backend && python3 db_init_territories.py
	@echo "✅ Database initialized!"

build: ## Build Lambda functions
	@echo "🔨 Building Lambda functions..."
	@sam build
	@echo "✅ Build complete!"

start-api: ## Start backend API
	@echo "🚀 Starting API on http://localhost:3000"
	@sam local start-api --env-vars env.json

start-frontend: ## Start frontend dev server
	@echo "🚀 Starting frontend on http://localhost:5173"
	@cd frontend && npm run dev

test-api: ## Test API endpoints
	@echo "Testing territories endpoint..."
	@curl -s http://localhost:3000/territories/miami | jq '.'
	@echo ""
	@echo "Testing clubs endpoint..."
	@curl -s http://localhost:3000/territories/miami/clubs | jq '.'

test-auth: ## Test Strava OAuth
	@echo "Opening Strava OAuth flow..."
	@open http://localhost:3000/auth

logs-localstack: ## Show LocalStack logs
	@docker-compose logs -f localstack

logs-api: ## Show SAM local API logs
	@sam local logs

clean: ## Clean build artifacts
	@echo "🧹 Cleaning build artifacts..."
	@rm -rf .aws-sam
	@echo "✅ Clean complete!"

dev: start-localstack build start-api ## Start full development environment

status: ## Check service status
	@echo "Service Status:"
	@echo ""
	@echo "LocalStack:"
	@docker ps --filter name=localstack --format "  {{.Status}}" | head -1 || echo "  Not running"
	@echo ""
	@echo "API:"
	@curl -s http://localhost:3000/territories/miami > /dev/null 2>&1 && echo "  Running ✅" || echo "  Not running ❌"
	@echo ""
	@echo "Frontend:"
	@curl -s http://localhost:5173 > /dev/null 2>&1 && echo "  Running ✅" || echo "  Not running ❌"

install-frontend: ## Install frontend dependencies
	@echo "📦 Installing frontend dependencies..."
	@cd frontend && npm install
	@echo "✅ Frontend dependencies installed!"

install-backend: ## Install backend dependencies
	@echo "📦 Installing backend dependencies..."
	@cd backend && pip install -r requirements.txt
	@echo "✅ Backend dependencies installed!"

install: install-backend install-frontend ## Install all dependencies

first-run: install setup start-localstack build ## Complete first-time setup
	@echo ""
	@echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo "  ✨ First-time setup complete!"
	@echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
	@echo ""
	@echo "🚀 Next, open two terminals:"
	@echo ""
	@echo "  Terminal 1: make start-api"
	@echo "  Terminal 2: make start-frontend"
	@echo ""
	@echo "Then open http://localhost:5173"
	@echo ""