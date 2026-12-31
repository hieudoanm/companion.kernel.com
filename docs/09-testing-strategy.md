# 09 — Testing strategy

## Qt desktop

- Unit tests cover stream conversion, metrics, quality detection, geometry,
  channel inspection, export, SNIRF, archive loading, controller behavior, and
  application wiring.
- `QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke` verifies
  application startup without a display.
- `scripts/capture_screenshots.py` produces deterministic visual evidence across
  pages, themes, compact layouts, artifact states, events, channel inspection,
  and archive review.
- Ruff checks lint and formatting.

## Landing

- ESLint validates React/Next.js rules.
- `tsc --noEmit` validates TypeScript.
- `scripts/validate.mjs` checks required static-export configuration, files,
  content, and scientific guardrail language.
- `next build` proves the static export path.

## Data toolkit

- pytest validates the original benchmarking/data package.
- Ruff checks lint.
- Large dataset download behavior remains opt-in and byte-capped.

## CI

GitHub Actions independently validates the landing, Qt application, and data
package. Landing CI also deploys the static site to GitHub Pages. Visual
screenshot archives may be uploaded as workflow artifacts but are not a
substitute for tests.
