.PHONY: lint test dev docker-up docker-down

lint:
	python -m ruff check .

test:
	python -m pytest -q --maxfail=1

dev:
	python -m uvicorn src.api.main:app --reload

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down