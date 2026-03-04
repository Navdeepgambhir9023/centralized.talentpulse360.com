.PHONY: test test-unit test-integration coverage lint

test:
	python -m pytest tests/ -v

test-unit:
	python -m pytest tests/unit/ -v

test-integration:
	python -m pytest tests/integration/ -v

coverage:
	python -m pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=80

lint:
	python -m ruff check app/ tests/
