.PHONY: help install migrate run seed test lint format superuser collectstatic check

help:
	@echo "Common commands:"
	@echo "  make install        Install dev dependencies"
	@echo "  make migrate        Apply database migrations"
	@echo "  make run            Run the development server"
	@echo "  make seed           Load sample placeholder data"
	@echo "  make superuser      Create an admin superuser"
	@echo "  make test           Run the test suite"
	@echo "  make lint           Run ruff + black --check"
	@echo "  make format         Auto-format with black + ruff --fix"
	@echo "  make collectstatic  Collect static files"
	@echo "  make check          Run Django deploy checks"

install:
	pip install -r requirements/dev.txt

migrate:
	python manage.py migrate

run:
	python manage.py runserver

seed:
	python manage.py seed_data

superuser:
	python manage.py createsuperuser

test:
	pytest

lint:
	ruff check .
	black --check .

format:
	black .
	ruff check --fix .

collectstatic:
	python manage.py collectstatic --noinput

check:
	python manage.py check --deploy
