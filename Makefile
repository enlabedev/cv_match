.PHONY: lint format test clean

install:
	pip install -r requirements.txt
	pip install -e .

lint:
	ruff check .

format:
	ruff check --fix .

test:
	python -m pytest

clean:
	rm -rf .pytest_cache .coverage .ruff_cache build dist *.egg-info
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -delete
