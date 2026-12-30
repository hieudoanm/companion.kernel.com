.PHONY: screenshots-qt dev-landing build-landing lint-landing test-landing test-qt lint-qt smoke-qt test-data lint-data test lint ci

dev-landing:
	pnpm --filter @kernel-companion/landing dev

build-landing:
	pnpm --filter @kernel-companion/landing build

lint-landing:
	pnpm --filter @kernel-companion/landing lint

test-landing:
	pnpm --filter @kernel-companion/landing test

test-qt:
	cd packages/apps/cross/qt && uv run pytest

lint-qt:
	cd packages/apps/cross/qt && uv run ruff check .

smoke-qt:
	cd packages/apps/cross/qt && QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke

screenshots-qt:
	cd packages/apps/cross/qt && uv run python scripts/capture_screenshots.py

test-data:
	cd packages/data && uv run pytest

lint-data:
	cd packages/data && uv run ruff check .

test: test-landing test-qt test-data
lint: lint-landing lint-qt lint-data
ci: lint test smoke-qt build-landing
