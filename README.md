# companion.kernel.com

Kernel Companion is a local-first workstation for Kernel Flow time-domain fNIRS
(TD-fNIRS) and integrated EEG telemetry, plus the existing leakage-aware Kernel
Cognitive Aging data/benchmarking toolkit.

## Structure

- `packages/apps/cross/qt` — PySide6 + QtQuick/QML Kernel Companion desktop app.
- `packages/landing` — static-export Next.js landing site for GitHub Pages.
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
acquisition driver. Session review includes quick manual markers, Kernel task
event alignment, trend overlays, estimated sampling rates, long/short
optical-channel inventory, sensor-space module geometry, and separation-class
diagnostics, plus real-time optical/EEG artifact and signal-integrity alerts.


## Application specification

The detailed product-level feature inventory, completion roadmap, scientific
boundaries, and hardware-validation gates are documented in
[docs/APPLICATION.md](docs/APPLICATION.md).

## Desktop screenshots

Synthetic-telemetry captures of the PySide6/QtQuick workstation:

| Dark theme | Light theme |
| --- | --- |
| [![Live session in dark theme](packages/apps/cross/qt/screenshots/live-dark.png)](packages/apps/cross/qt/screenshots/live-dark.png) | [![Live session in light theme](packages/apps/cross/qt/screenshots/live-light.png)](packages/apps/cross/qt/screenshots/live-light.png) |
| [![Analysis in dark theme](packages/apps/cross/qt/screenshots/analysis-dark.png)](packages/apps/cross/qt/screenshots/analysis-dark.png) | [![Analysis in light theme](packages/apps/cross/qt/screenshots/analysis-light.png)](packages/apps/cross/qt/screenshots/analysis-light.png) |
| [![Sensor-space geometry in dark theme](packages/apps/cross/qt/screenshots/geometry-dark.png)](packages/apps/cross/qt/screenshots/geometry-dark.png) | [![Sensor-space geometry in light theme](packages/apps/cross/qt/screenshots/geometry-light.png)](packages/apps/cross/qt/screenshots/geometry-light.png) |
| [![Quality diagnostics in dark theme](packages/apps/cross/qt/screenshots/quality-dark.png)](packages/apps/cross/qt/screenshots/quality-dark.png) | [![Quality diagnostics in light theme](packages/apps/cross/qt/screenshots/quality-light.png)](packages/apps/cross/qt/screenshots/quality-light.png) |
| [![Settings in dark theme](packages/apps/cross/qt/screenshots/settings-dark.png)](packages/apps/cross/qt/screenshots/settings-dark.png) | [![Settings in light theme](packages/apps/cross/qt/screenshots/settings-light.png)](packages/apps/cross/qt/screenshots/settings-light.png) |

Artifact-alert and quality-trend captures:

| Dark theme | Light theme |
| --- | --- |
| [![Artifact quality review in dark theme](packages/apps/cross/qt/screenshots/quality-artifact-dark.png)](packages/apps/cross/qt/screenshots/quality-artifact-dark.png) | [![Artifact quality review in light theme](packages/apps/cross/qt/screenshots/quality-artifact-light.png)](packages/apps/cross/qt/screenshots/quality-artifact-light.png) |

Event timeline, quick-marker, and trend-overlay captures:

| Dark theme | Light theme |
| --- | --- |
| [![Live event controls in dark theme](packages/apps/cross/qt/screenshots/live-events-dark.png)](packages/apps/cross/qt/screenshots/live-events-dark.png) | [![Live event controls in light theme](packages/apps/cross/qt/screenshots/live-events-light.png)](packages/apps/cross/qt/screenshots/live-events-light.png) |
| [![Analysis event timeline in dark theme](packages/apps/cross/qt/screenshots/analysis-events-dark.png)](packages/apps/cross/qt/screenshots/analysis-events-dark.png) | [![Analysis event timeline in light theme](packages/apps/cross/qt/screenshots/analysis-events-light.png)](packages/apps/cross/qt/screenshots/analysis-events-light.png) |

Minimum-size layout checks:

| Compact live session | Compact analysis |
| --- | --- |
| [![Compact live session in dark theme](packages/apps/cross/qt/screenshots/live-compact-dark.png)](packages/apps/cross/qt/screenshots/live-compact-dark.png) | [![Compact analysis in light theme](packages/apps/cross/qt/screenshots/analysis-compact-light.png)](packages/apps/cross/qt/screenshots/analysis-compact-light.png) |

| Compact geometry, dark | Compact geometry, light |
| --- | --- |
| [![Compact geometry in dark theme](packages/apps/cross/qt/screenshots/geometry-compact-dark.png)](packages/apps/cross/qt/screenshots/geometry-compact-dark.png) | [![Compact geometry in light theme](packages/apps/cross/qt/screenshots/geometry-compact-light.png)](packages/apps/cross/qt/screenshots/geometry-compact-light.png) |
| [![Compact quality diagnostics in dark theme](packages/apps/cross/qt/screenshots/quality-compact-dark.png)](packages/apps/cross/qt/screenshots/quality-compact-dark.png) | [![Compact quality diagnostics in light theme](packages/apps/cross/qt/screenshots/quality-compact-light.png)](packages/apps/cross/qt/screenshots/quality-compact-light.png) |

## Landing site

```bash
pnpm install
pnpm --filter @kernel-companion/landing dev
pnpm --filter @kernel-companion/landing lint
pnpm --filter @kernel-companion/landing typecheck
pnpm --filter @kernel-companion/landing test
pnpm --filter @kernel-companion/landing build
```

The production static export is configured for
`https://hieudoanm.github.io/companion.kernel.com/` and deployed through the
landing CI workflow.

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
