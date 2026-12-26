# Contributing to kernel.cognitive.aging.fm

Thanks for your interest! This is a research codebase for leakage-aware
benchmarking and TD-fNIRS representation learning — keep changes focused,
reproducible, and explicit about data leakage boundaries.

## Development setup

```bash
git clone https://github.com/hieudoanm/kernel.cognitive.aging.fm
cd kernel.cognitive.aging.fm

uv sync --python 3.12 --group dev              # core setup
uv sync --python 3.12 --group dev --extra signals   # + signal processing
uv sync --python 3.12 --group dev --extra torch     # + representation learning

uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

## Ground rules

- **uv only** — no pip/poetry/conda; Python `>=3.12`, dependencies pinned in
  `uv.lock`.
- **Leakage discipline** — subject/disjoint splits are the point of the
  project. Never introduce train/eval overlap, target leakage, or
  preprocessing fit on test data, even in example code.
- **Storage-light design** — the project is built for machines that cannot
  store the full dataset. Streaming and shard-wise processing are deliberate;
  do not add code paths that assume the whole corpus fits on disk or in RAM.
- **No big downloads locally** — dataset pulls and training-scale runs belong
  in CI/runner workflows, not in unit tests. Tiny synthetic fixtures are fine.
- **Tests** — `uv run pytest -q` must stay green; keep coverage of the core
  benchmarking logic high.
- **Style** — ruff for lint and formatting; no unrelated formatting churn.

## Pull requests

1. Fork and branch from `master`.
2. Run the validation commands above.
3. Open a PR with a clear title and a short explanation of the _why_ —
   include benchmark numbers when a change affects model or evaluation
   behaviour.

## Reporting issues

Use the [issue tracker](https://github.com/hieudoanm/kernel.cognitive.aging.fm/issues).
For benchmarking bugs, include the split configuration and the exact command
you ran.
