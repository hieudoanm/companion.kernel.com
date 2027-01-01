# AGENTS.md — companion.kernel.com

Local-first Kernel Flow TD-fNIRS/EEG workstation and Kernel Cognitive Aging
analysis toolkit.

## Structure

- `packages/apps/cross/qt` — PySide6 + QtQuick/QML desktop application.
- `packages/landing` — static-export Next.js landing site deployed to GitHub Pages.
- `packages/data` — original leakage-aware benchmarking/data package.

## Commands

```bash
pnpm install
pnpm --filter @companion.kernel.com/landing lint
pnpm --filter @companion.kernel.com/landing typecheck
pnpm --filter @companion.kernel.com/landing test
pnpm --filter @companion.kernel.com/landing build

cd packages/apps/cross/qt
uv sync --group dev
uv run pytest
uv run ruff check .
QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
uv run python scripts/capture_screenshots.py

cd packages/data
uv sync --python 3.12 --group dev
uv run pytest
uv run ruff check .
```

## Conventions

- The landing site is a static export with production base path
  `/companion.kernel.com`; do not add server-only Next.js features.
- Landing copy must prefer accurate implementation status over aspirational
  feature claims.
- Keep acquisition, signal processing, visualization, and QML separate.
- Real Kernel hardware support implements the same `read()` acquisition
  boundary as synthetic telemetry; hardware-specific behavior belongs in
  `core/stream.py` or a dedicated hardware module.
- Potentially blocking kortex/device operations and exports must not run on the
  GUI thread.
- Do not describe TD-fNIRS moment heuristics as validated HbO/HbR, diagnostic
  biomarkers, cortical source localization, or neurofeedback unless the
  implementation actually performs and validates those operations.
- Never download the full OpenNeuro dataset on this machine; it is about
  265–267 GB. Metadata parquet tables are small and may be cached in
  `packages/data/data/metadata/`. Download `.snirf` files only through explicit
  byte-capped manifests.
- `data/` and `artifacts/` are local, reproducible outputs and must not receive
  new committed files.

## Git

- Do not add Devin attribution to commits.
