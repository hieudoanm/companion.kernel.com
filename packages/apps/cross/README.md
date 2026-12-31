# packages/apps/cross — cross-platform applications

Applications intended to ship across desktop operating systems from one
codebase.

| Path         | Framework             | Application                          |
| ------------ | --------------------- | ------------------------------------ |
| [`qt/`](qt/) | PySide6 + QtQuick/QML | Kernel Companion desktop workstation |

## qt — desktop workstation

The Qt application is the primary product surface. It acquires Kernel-shaped
TD-fNIRS moments and integrated EEG through the official SDK boundary or
deterministic synthetic telemetry, then exposes:

- live optical and EEG traces;
- pause-aware session timing and quick event markers;
- coupling, retention, optical availability, and EEG contact quality;
- artifact-intensity trends and edge-triggered quality events;
- source-detector geometry, module maps, and separation classes;
- searchable optical-channel inspection with selected-channel ΔOD traces;
- editable session metadata and nominal wavelengths;
- compressed local exports, human-readable reports, validated SNIRF 1.1 files;
- static companion-archive validation and review;
- dark and light monochrome themes across seven application pages.

See [`qt/README.md`](qt/README.md) for complete feature documentation,
architecture notes, hardware setup, and the screenshot gallery.

## Install

Remote installer, building from source:

```bash
curl -fsSL https://raw.githubusercontent.com/hieudoanm/companion.kernel.com/master/scripts/install.sh | sh
```

Local source checkout:

```bash
cd packages/apps/cross/qt
uv sync --group dev
uv run kernel-companion
```

The application starts with hardware-free synthetic Kernel-shaped telemetry.
Live hardware requires the local `kortex` acquisition driver and the public
Kernel SDK environment.

## Development validation

```bash
cd packages/apps/cross/qt
uv run pytest
uv run ruff check .
uv run ruff format --check .
QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
uv run python scripts/capture_screenshots.py
```

Deterministic screenshots live in `qt/screenshots/dark/` and
`qt/screenshots/light/`; regenerate them with the capture script rather than
editing PNGs by hand.

## Continuous integration

[CI — Cross-Platform Qt Desktop](../../../.github/workflows/ci-cross-qt.yaml)
runs Ruff lint/format checks, tests, an offscreen application smoke test, and a
screenshot-gallery capture/upload on Ubuntu.

## Scientific caveat

Kernel Companion is research software. Moment-domain optical trends, geometry
maps, quality alerts, and EEG summaries are measurement and acquisition-review
aids; they are not diagnostic output, validated hemoglobin concentrations,
anatomical source localization, artifact-corrected physiology, or neurofeedback.
