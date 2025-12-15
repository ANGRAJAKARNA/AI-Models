# Smart Resume Recommender - Makefile
# Common commands for development and deployment

.PHONY: install run test docker-build docker-run clean lint help

# Default target
help:
	@echo "Smart Resume Recommender - Available Commands"
	@echo "=============================================="
	@echo "  make install      - Install Python dependencies"
	@echo "  make run          - Run Streamlit app locally"
	@echo "  make test         - Run pytest tests"
	@echo "  make docker-build - Build Docker image"
	@echo "  make docker-run   - Run Docker container"
	@echo "  make clean        - Remove cache and temp files"
	@echo "  make lint         - Run linting (if available)"

# Install dependencies
install:
	pip install -r requirements.txt
	python -m spacy download en_core_web_sm
	python -m nltk.downloader punkt punkt_tab

# Run the Streamlit app locally
run:
	streamlit run app.py

# Run tests
test:
	pytest tests/ -v

# Build Docker image
docker-build:
	docker build -t smart-resume-recommender .

# Run Docker container
docker-run:
	docker run -p 8501:8501 smart-resume-recommender

# Run with docker-compose
docker-up:
	docker-compose up -d

# Stop docker-compose
docker-down:
	docker-compose down

# Clean up cache files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".DS_Store" -delete 2>/dev/null || true

# Lint (optional - requires ruff or flake8)
lint:
	@which ruff > /dev/null && ruff check . || echo "ruff not installed, skipping lint"

