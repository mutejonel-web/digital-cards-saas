.PHONY: help install setup run-server run-bot run-all clean lint format test migrate

help:
	@echo "Digital Cards SaaS - Available Commands"
	@echo "========================================"
	@echo "make install      - Install dependencies"
	@echo "make setup        - Complete setup (install + env)"
	@echo "make run-server   - Run FastAPI server"
	@echo "make run-bot      - Run Telegram bot"
	@echo "make run-all      - Run both server and bot"
	@echo "make clean        - Remove cache and build files"
	@echo "make lint         - Run code linting"
	@echo "make format       - Format code with black"
	@echo "make test         - Run tests"
	@echo "make db-init      - Initialize database"
	@echo "make shell        - Open Python shell with app context"

install:
	pip install -r requirements.txt

setup: install
	@echo "✓ Dependencies installed"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✓ Created .env file - please update with your Telegram token"; \
	fi

run-server:
	python run_server.py

run-bot:
	python run_bot.py

run-all:
	@echo "Starting server and bot..."
	@echo "Server running on http://localhost:8000"
	@echo "Bot running in polling mode"
	@echo "Open new terminals for each:"
	@echo "Terminal 1: make run-server"
	@echo "Terminal 2: make run-bot"

clean:
	rm -rf __pycache__ .pytest_cache .coverage htmlcov
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete

lint:
	flake8 app/ --max-line-length=100
	pylint app/ --disable=C0111

format:
	black app/ run_*.py

db-init:
	python -c "from app.database import init_db; init_db(); print('✓ Database initialized')"

shell:
	python -i -c "from app.database import SessionLocal; from app.models import Card; db = SessionLocal(); print('python shell loaded with db session')"

# Development setup
dev-setup: setup
	pip install pylint flake8 black pytest pytest-asyncio
	@echo "✓ Development dependencies installed"

# Production build
build:
	pip install -r requirements.txt
	python -m py_compile app/*.py
	@echo "✓ Build checks passed"

# Docker support
docker-build:
	docker build -t digital-cards-saas .

docker-run:
	docker run -p 8000:8000 -v $(PWD)/uploads:/app/uploads digital-cards-saas
