.PHONY: help install dev build lint test typecheck format format-check screenshots-qt \
	dev-landing build-landing lint-landing test-landing typecheck-landing test-qt lint-qt \
	format-qt smoke-qt test-data lint-data validate-assets sync-assets ci

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install: ## Install JavaScript workspace dependencies
	pnpm install

dev: ## Start the landing development server
	pnpm dev

build: ## Build JavaScript packages
	pnpm build

lint: lint-landing lint-qt lint-data ## Run all linters

test: test-landing test-qt test-data ## Run all tests

typecheck: typecheck-landing ## Run TypeScript checks

format: ## Format JavaScript, documentation, and configuration files
	pnpm format

format-check: ## Check JavaScript, documentation, and configuration formatting
	pnpm format:check

dev-landing: ## Start the landing development server
	pnpm --filter @companion.kernel.com/landing dev

build-landing: ## Build the static landing site
	pnpm --filter @companion.kernel.com/landing build

lint-landing: ## Lint the landing site
	pnpm --filter @companion.kernel.com/landing lint

test-landing: ## Validate landing content
	pnpm --filter @companion.kernel.com/landing test

typecheck-landing: ## Type-check the landing site
	pnpm --filter @companion.kernel.com/landing typecheck

test-qt: ## Test the Qt desktop application
	cd packages/apps/cross/qt && uv run pytest

lint-qt: ## Lint the Qt desktop application
	cd packages/apps/cross/qt && uv run ruff check .

format-qt: ## Check Qt Python formatting
	cd packages/apps/cross/qt && uv run ruff format --check .

smoke-qt: ## Smoke-test the Qt desktop application offscreen
	cd packages/apps/cross/qt && QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke

screenshots-qt: ## Regenerate the Qt demo screenshot gallery
	cd packages/apps/cross/qt && uv run python scripts/capture_screenshots.py

test-data: ## Test the data toolkit
	cd packages/data && uv run pytest

lint-data: ## Lint the data toolkit
	cd packages/data && uv run ruff check .

validate-assets: ## Regenerate raster branding from SVG masters
	./assets/svg-to-png.sh

sync-assets: validate-assets ## Sync branding into package public assets
	./assets/sync-assets.sh

ci: format-check lint typecheck test format-qt smoke-qt build-landing ## Run the main local verification suite
