.PHONY: test-qt lint-qt smoke-qt test-data lint-data test lint

test-qt:
	cd packages/apps/cross/qt && uv run pytest

lint-qt:
	cd packages/apps/cross/qt && uv run ruff check .

smoke-qt:
	cd packages/apps/cross/qt && QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke

test-data:
	cd packages/data && uv run pytest

lint-data:
	cd packages/data && uv run ruff check .

test: test-qt test-data
lint: lint-qt lint-data
