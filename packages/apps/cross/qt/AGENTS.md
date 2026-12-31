# Kernel Companion Desktop (Qt)

PySide6 + QtQuick/QML local-first workstation for Kernel Flow TD-fNIRS and
integrated EEG telemetry.

## Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run kernel-companion
QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
uv run python scripts/capture_screenshots.py
```

## Architecture

- `core/model.py` — modality-aware telemetry chunks; optical, EEG, retained
  quality, and events keep separate clocks because Kernel streams are not
  sample-aligned.
- `core/stream.py` — acquisition boundary. `KernelFlowStream` uses the official
  `kernel_sdk` client and `SyntheticKernelStream` produces Kernel-shaped data;
  both implement `read()`.
- `core/buffer.py` — bounded circular telemetry storage.
- `core/metrics.py` — transparent optical quality/moment and EEG spectral
  summaries; no scientific logic in QML.
- `core/export.py` — local compressed telemetry, metadata, SNIRF/report export.
- `core/snirf.py` — SNIRF 1.1 TD-fNIRS moment HDF5 writer.
- `core/archive.py` — companion archive validation/loading for static review.
- `core/channel_inspector.py` — optical channel inventory/filter/detail logic.
- `controllers/session.py` — GUI-thread session state and worker-boundary
  hardware/export jobs exposed to QML.
- `controllers/theme.py` — dark/light design tokens.
- `qml/` — Live, Analysis, Channels, Geometry, Quality, Archive, and Settings pages.

## Conventions

- Keep acquisition, metrics, rendering, and UI separate.
- SDK callbacks must remain cheap. Moment-array conversion belongs in the
  acquisition worker, never inline in the high-frequency SDK callback or QML.
- Potentially blocking kortex operations (`initialize`, `tune`, laser control,
  recording, waiting for SNIRF) and export work run behind the controller
  worker boundary.
- Do not present TD-fNIRS moment heuristics as validated HbO/HbR, diagnostic
  measurements, cortical source localization, or neurofeedback.
- If laser control is implemented, always provide an explicit off path and use
  `CommandTarget.LocalOffline` for the local workflow.
