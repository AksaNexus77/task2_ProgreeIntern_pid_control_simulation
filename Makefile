.PHONY: install app api test lint format docker-up docker-down

install:
	pip install -r requirements-dev.txt

app:
	python run.py app

api:
	python run.py api

test:
	python run.py test

lint:
	flake8 src app api tests config

format:
	black src app api tests config
	isort src app api tests config

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down
