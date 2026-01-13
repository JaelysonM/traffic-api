.PHONY: install train run test clean setup venv

VENV = .venv
PYTHON = $(VENV)/bin/python
PIP = $(VENV)/bin/pip
UVICORN = $(VENV)/bin/uvicorn

venv:
	@echo "Creating virtual environment..."
	python3 -m venv $(VENV)
	@echo "Virtual environment created at $(VENV)/"

install: venv
	@echo "Installing dependencies..."
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "Dependencies installed successfully"

setup: install
	@echo "Setup complete. Run 'make train' to train the model."

train:
	@echo "Training model..."
	$(PYTHON) train_model.py

run:
	@echo "Starting API server on port 8000..."
	@echo "API: http://localhost:8000"
	@echo "Docs: http://localhost:8000/docs"
	$(UVICORN) app:app --host 0.0.0.0 --port 8000 --reload

test:
	@echo "Testing API endpoint..."
	curl -X POST "http://localhost:8000/predict" \
		-H "Content-Type: multipart/form-data" \
		-F "file=@test_image.jpg"

clean:
	@echo "Cleaning temporary files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Cleanup complete"

clean-all: clean
	@echo "Removing virtual environment..."
	rm -rf $(VENV)
	@echo "Virtual environment removed"

help:
	@echo "Available commands:"
	@echo "  make setup      - Create venv and install dependencies (first time setup)"
	@echo "  make venv       - Create virtual environment only"
	@echo "  make install    - Install/update dependencies"
	@echo "  make train      - Train the model"
	@echo "  make run        - Start the API server"
	@echo "  make test       - Test API endpoint"
	@echo "  make clean      - Remove temporary files"
	@echo "  make clean-all  - Remove venv and temporary files"
