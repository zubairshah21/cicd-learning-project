# Run the same checks locally that CI runs in the cloud.

.PHONY: install lint format test run docker-build docker-run ci

install:
	pip install -r requirements-dev.txt

lint:
	ruff check .
	ruff format --check .

format:
	ruff format .
	ruff check --fix .

test:
	pytest --cov=app --cov-report=term-missing

run:
	python -m app.main

docker-build:
	docker build -t cicd-learning-project:local .

docker-run:
	docker run --rm -p 8000:8000 cicd-learning-project:local

ci: lint test docker-build
