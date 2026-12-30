.PHONY: sync test lint run smoke

sync:
	uv sync --group dev

test:
	uv run pytest

lint:
	uv run ruff check .

run:
	uv run kernel-companion

smoke:
	QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
