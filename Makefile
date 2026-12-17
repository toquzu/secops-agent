
.PHONY: run test eval lint

run:
	python main.py

test:
	python -m pytest

eval:
	python evals/run_eval.py

lint:
	python -m ruff check .
