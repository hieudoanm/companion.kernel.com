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
- `.github/` — ownership, community files, issue/PR templates, and CI workflows.
- `.husky/` — lint-staged and Conventional Commit Git hooks.
- `assets/` — canonical monochrome branding vectors and generated rasters.
- `docs/` — numbered product, architecture, operations, and research documents.
- `scripts/` — local development, installation, and verification helpers.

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
diagnostics, real-time optical/EEG artifact and signal-integrity alerts,
per-channel optical inspection, editable session metadata, SNIRF/report export,
and static companion-archive review.

## Application specification

The detailed product-level feature inventory, completion roadmap, scientific
boundaries, and hardware-validation gates are documented in
[docs/APPLICATION.md](docs/APPLICATION.md).

## Desktop screenshot gallery

Synthetic-telemetry captures of the complete PySide6/QtQuick workstation. Images are organized under `screenshots/dark/` and `screenshots/light/`; the gallery includes every page in both themes, every compact minimum-size page layout, event and artifact states, and a real synthetic acquisition → export → archive-review round trip.

### Full-size application pages

| Dark theme                                                                                                                                               | Light theme                                                                                                                                                 |
| -------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [![Live session in dark theme](packages/apps/cross/qt/screenshots/dark/live.png)](packages/apps/cross/qt/screenshots/dark/live.png)                      | [![Live session in light theme](packages/apps/cross/qt/screenshots/light/live.png)](packages/apps/cross/qt/screenshots/light/live.png)                      |
| [![Analysis in dark theme](packages/apps/cross/qt/screenshots/dark/analysis.png)](packages/apps/cross/qt/screenshots/dark/analysis.png)                  | [![Analysis in light theme](packages/apps/cross/qt/screenshots/light/analysis.png)](packages/apps/cross/qt/screenshots/light/analysis.png)                  |
| [![Optical channel inspector in dark theme](packages/apps/cross/qt/screenshots/dark/channels.png)](packages/apps/cross/qt/screenshots/dark/channels.png) | [![Optical channel inspector in light theme](packages/apps/cross/qt/screenshots/light/channels.png)](packages/apps/cross/qt/screenshots/light/channels.png) |
| [![Sensor-space geometry in dark theme](packages/apps/cross/qt/screenshots/dark/geometry.png)](packages/apps/cross/qt/screenshots/dark/geometry.png)     | [![Sensor-space geometry in light theme](packages/apps/cross/qt/screenshots/light/geometry.png)](packages/apps/cross/qt/screenshots/light/geometry.png)     |
| [![Quality diagnostics in dark theme](packages/apps/cross/qt/screenshots/dark/quality.png)](packages/apps/cross/qt/screenshots/dark/quality.png)         | [![Quality diagnostics in light theme](packages/apps/cross/qt/screenshots/light/quality.png)](packages/apps/cross/qt/screenshots/light/quality.png)         |
| [![Archive review in dark theme](packages/apps/cross/qt/screenshots/dark/archive.png)](packages/apps/cross/qt/screenshots/dark/archive.png)              | [![Archive review in light theme](packages/apps/cross/qt/screenshots/light/archive.png)](packages/apps/cross/qt/screenshots/light/archive.png)              |
| [![Settings and metadata in dark theme](packages/apps/cross/qt/screenshots/dark/settings.png)](packages/apps/cross/qt/screenshots/dark/settings.png)     | [![Settings and metadata in light theme](packages/apps/cross/qt/screenshots/light/settings.png)](packages/apps/cross/qt/screenshots/light/settings.png)     |

### Workflow-state captures

| Dark theme                                                                                                                                                                | Light theme                                                                                                                                                               |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [![Artifact quality review in dark theme](packages/apps/cross/qt/screenshots/dark/quality-artifact.png)](packages/apps/cross/qt/screenshots/dark/quality-artifact.png)    | [![Artifact quality review in light theme](packages/apps/cross/qt/screenshots/light/quality-artifact.png)](packages/apps/cross/qt/screenshots/light/quality-artifact.png) |
| [![Live event controls in dark theme](packages/apps/cross/qt/screenshots/dark/live-events.png)](packages/apps/cross/qt/screenshots/dark/live-events.png)                  | [![Live event controls in light theme](packages/apps/cross/qt/screenshots/light/live-events.png)](packages/apps/cross/qt/screenshots/light/live-events.png)               |
| [![Analysis event timeline in dark theme](packages/apps/cross/qt/screenshots/dark/analysis-events.png)](packages/apps/cross/qt/screenshots/dark/analysis-events.png)      | [![Analysis event timeline in light theme](packages/apps/cross/qt/screenshots/light/analysis-events.png)](packages/apps/cross/qt/screenshots/light/analysis-events.png)   |
| [![Loaded archive review in dark theme](packages/apps/cross/qt/screenshots/dark/archive-review.png)](packages/apps/cross/qt/screenshots/dark/archive-review.png)          | [![Loaded archive review in light theme](packages/apps/cross/qt/screenshots/light/archive-review.png)](packages/apps/cross/qt/screenshots/light/archive-review.png)       |
| [![Archived analysis trend and event review](packages/apps/cross/qt/screenshots/dark/analysis-archive.png)](packages/apps/cross/qt/screenshots/dark/analysis-archive.png) | [![Archived sensor-space geometry review](packages/apps/cross/qt/screenshots/dark/geometry-archive.png)](packages/apps/cross/qt/screenshots/dark/geometry-archive.png)    |

### Compact minimum-size layouts

| Dark theme                                                                                                                                                                       | Light theme                                                                                                                                                                         |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [![Compact live session in dark theme](packages/apps/cross/qt/screenshots/dark/live-compact.png)](packages/apps/cross/qt/screenshots/dark/live-compact.png)                      | [![Compact live session in light theme](packages/apps/cross/qt/screenshots/light/live-compact.png)](packages/apps/cross/qt/screenshots/light/live-compact.png)                      |
| [![Compact analysis in dark theme](packages/apps/cross/qt/screenshots/dark/analysis-compact.png)](packages/apps/cross/qt/screenshots/dark/analysis-compact.png)                  | [![Compact analysis in light theme](packages/apps/cross/qt/screenshots/light/analysis-compact.png)](packages/apps/cross/qt/screenshots/light/analysis-compact.png)                  |
| [![Compact optical channel inspector in dark theme](packages/apps/cross/qt/screenshots/dark/channels-compact.png)](packages/apps/cross/qt/screenshots/dark/channels-compact.png) | [![Compact optical channel inspector in light theme](packages/apps/cross/qt/screenshots/light/channels-compact.png)](packages/apps/cross/qt/screenshots/light/channels-compact.png) |
| [![Compact sensor-space geometry in dark theme](packages/apps/cross/qt/screenshots/dark/geometry-compact.png)](packages/apps/cross/qt/screenshots/dark/geometry-compact.png)     | [![Compact sensor-space geometry in light theme](packages/apps/cross/qt/screenshots/light/geometry-compact.png)](packages/apps/cross/qt/screenshots/light/geometry-compact.png)     |
| [![Compact quality diagnostics in dark theme](packages/apps/cross/qt/screenshots/dark/quality-compact.png)](packages/apps/cross/qt/screenshots/dark/quality-compact.png)         | [![Compact quality diagnostics in light theme](packages/apps/cross/qt/screenshots/light/quality-compact.png)](packages/apps/cross/qt/screenshots/light/quality-compact.png)         |
| [![Compact archive review in dark theme](packages/apps/cross/qt/screenshots/dark/archive-compact.png)](packages/apps/cross/qt/screenshots/dark/archive-compact.png)              | [![Compact archive review in light theme](packages/apps/cross/qt/screenshots/light/archive-compact.png)](packages/apps/cross/qt/screenshots/light/archive-compact.png)              |
| [![Compact settings and metadata in dark theme](packages/apps/cross/qt/screenshots/dark/settings-compact.png)](packages/apps/cross/qt/screenshots/dark/settings-compact.png)     | [![Compact settings and metadata in light theme](packages/apps/cross/qt/screenshots/light/settings-compact.png)](packages/apps/cross/qt/screenshots/light/settings-compact.png)     |

## Landing site

```bash
pnpm install
pnpm --filter @companion.kernel.com/landing dev
pnpm --filter @companion.kernel.com/landing lint
pnpm --filter @companion.kernel.com/landing typecheck
pnpm --filter @companion.kernel.com/landing test
pnpm --filter @companion.kernel.com/landing build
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
