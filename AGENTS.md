# Agent notes

## Verification

- Create/update the environment: `uv sync --python 3.12 --group dev`
- Run tests: `uv run pytest`
- Run lint: `uv run ruff check .`

## Data boundaries

- Never download the full OpenNeuro dataset on this machine; it is about 265–267 GB.
- Metadata parquet tables are small and may be cached in `data/metadata/`.
- Download `.snirf` files only through explicit byte-capped manifests.
- `data/` and `artifacts/` are local, reproducible outputs and must not be committed.

## Git

- Do not add Devin attribution to commits.
