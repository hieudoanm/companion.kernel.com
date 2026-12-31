# Contributing to Kernel Companion

Thanks for contributing to Kernel Companion — a local-first Kernel Flow
TD-fNIRS/EEG workstation, static landing site, and leakage-aware data toolkit.

## Repository layout

- `packages/apps/cross/qt` — PySide6/QtQuick desktop application. Acquisition,
  metrics, quality, geometry, export, and QML are kept separate.
- `packages/landing` — static-export Next.js landing site deployed to GitHub
  Pages.
- `packages/data` — original leakage-aware benchmarking/data package.
- `assets/` — canonical branding vectors and generated rasters.
- `docs/` — numbered architecture/product documentation.
- `scripts/` — install, development, and verification helpers.

## Setup

```bash
pnpm install
scripts/dev.sh                                      # landing development server

cd packages/apps/cross/qt
uv sync --group dev
uv run pytest
uv run ruff check .

cd ../../data
uv sync --python 3.12 --group dev
uv run pytest
uv run ruff check .
```

## Workflow

- Branch from `master`; keep changes scoped.
- Husky + lint-staged run Prettier on staged web/docs/configuration files.
- commitlint enforces Conventional Commits (`feat:`, `fix:`, `docs:`, …).
- Run the gates before pushing:

```bash
make ci
```

## Conventions

- The landing is a static export: no API routes, server actions, or runtime
  backend. Production `basePath`/`assetPrefix` is `/companion.kernel.com`.
- Keep acquisition, signal processing, quality, visualization, export, and QML
  separate. Scientific logic does not belong in QML.
- Potentially blocking kortex/device operations and exports must not run on the
  GUI thread.
- Do not present TD-fNIRS moment heuristics as validated HbO/HbR, diagnostic
  measurements, cortical source localization, artifact correction, or
  neurofeedback.
- Do not commit subject-level data, raw human recordings, or identifying notes.
- Never download the full OpenNeuro dataset on this machine; it is hundreds of
  gigabytes. Use byte-capped manifests only.
- After changing branding SVGs in `assets/branding/svg/`, run
  `assets/svg-to-png.sh` and `assets/sync-assets.sh` and commit regenerated
  outputs.
- Kernel Companion is independent community software, not affiliated with or
  endorsed by Kernel.
