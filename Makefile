.PHONY: help install test lint format clean run-api run-cli docker-build docker-run

# Default target
help:
	@echo "AI Data Optimizer - Makefile Commands"
	@echo "======================================"
	@echo "install       - Install dependencies"
	@echo "test          - Run tests"
	@echo "test-cov      - Run tests with coverage"
	@echo "lint          - Run linting checks"
	@echo "format        - Format code with black"
	@echo "clean         - Remove generated files"
	@echo "run-api       - Start API server"
	@echo "run-cli       - Run CLI example"
	@echo "run-examples  - Run usage examples"
	@echo "docker-build  - Build Docker image"
	@echo "docker-run    - Run Docker container"
	@echo "docker-stop   - Stop Docker container"

# Installation
install:
	pip install -r requirements.txt
	python -c "import nltk; nltk.download('punkt', quiet=True); nltk.download('stopwords', quiet=True)"

install-dev:
	pip install -r requirements.txt
	pip install pytest pytest-cov black flake8 mypy

# Testing
test:
	pytest tests/ -v

test-cov:
	pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

# Code Quality
lint:
	flake8 src/ tests/ --max-line-length=100 --ignore=E203,W503
	mypy src/ --ignore-missing-imports

format:
	black src/ tests/ --line-length=100

# Cleanup
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	@echo "Cleaned up generated files"

# Running
run-api:
	python src/api_server.py

run-cli:
	python src/cli.py examples/sample_document.txt --summary

run-examples:
	python examples/usage_examples.py

# Docker
docker-build:
	docker build -t ai-data-optimizer:latest .

docker-run:
	docker-compose up -d

docker-stop:
	docker-compose down

docker-logs:
	docker-compose logs -f

# Development
dev-setup: install-dev
	@echo "Development environment ready!"

# Quick test on sample
quick-test:
	python src/cli.py examples/sample_document.txt -o output/test_output.json
	@echo "Output saved to output/test_output.json"
