# companion.kernel.com

Kernel Companion is a local-first workstation for Kernel Flow time-domain fNIRS
(TD-fNIRS) and integrated EEG telemetry, plus the existing leakage-aware Kernel
Cognitive Aging data/benchmarking toolkit.

## Structure

- `packages/apps/cross/qt` — PySide6 + QtQuick/QML Kernel Companion desktop app.
- `packages/data` — original `kernel.cognitive.aging.fm` Python package:
  metadata ingestion, selective byte-capped dataset access, leakage controls,
  reliability analyses, and TD-fNIRS modeling scaffold.

## Desktop app

```bash
cd packages/apps/cross/qt
uv sync --group dev
uv run kernel-companion
uv run pytest
uv run ruff check .
```

The app starts with hardware-free synthetic Kernel-shaped telemetry. Live
hardware uses the official Kernel SDK and requires the local `kortex`
acquisition driver.

## Data toolkit

```bash
cd packages/data
uv sync --python 3.12 --group dev
uv run pytest
uv run ruff check .
uv run kca-fm summary
```

Do not download the full OpenNeuro dataset on this machine; it is about
265–267 GB. Use explicit byte-capped manifests only.

## Scientific guardrails

- TD-fNIRS moment visualizations are not diagnostic measurements.
- Do not present optical topographies as source localization.
- Compare neural claims with leakage controls in `packages/data` before making
  decoding or biomarker claims.
