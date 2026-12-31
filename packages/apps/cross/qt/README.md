# Kernel Companion Desktop

A local-first PySide6/QtQuick workstation for Kernel Flow time-domain fNIRS
(TD-fNIRS) and integrated EEG telemetry.

The application is modeled on the companion-style acquisition architecture in
`companion.emotiv.com`: acquisition, signal processing, visualization, and QML
are separate; real hardware and synthetic development sources share the same
`read()` boundary.

## Features

- **Live Kernel Flow telemetry** through the official `kernel_sdk` client and a
  running local `kortex` acquisition driver.
- **Hardware-free synthetic source** matching Kernel telemetry shapes for UI
  and pipeline development.
- TD-fNIRS moment handling: zeroth moment/photon count (sum), mean time of
  flight, and time-of-flight variance at red and infrared wavelengths.
- Source-detector geometry-aware channel construction when `get_flow_locs()` is
  available, including long-separation channels that are more brain-sensitive.
  Endpoint probe coordinates are preserved for diagnostics and export.
- Integrated 500 Hz-class EEG voltage and contact-quality fraction display for
  the 32-wide Kernel EEG array (populated channels depend on hardware).
- Sensor-space module geometry map with click-to-inspect retained quality,
  valid channel links, and mean separation; probe projections remain
  measurement geometry, not anatomy or source localization.
- Source-detector separation-class review for short, transitional, and long
  channel composition.
- Session-scoped manual markers and Kernel task events with active-acquisition
  timestamps, quick marker controls, a review timeline, and trend overlays.
- Acquisition-health inventory: estimated optical/EEG sampling rates, sample
  counts, event counts, and long/short source-detector channel classes.
- Real-time quality and artifact diagnostics: optical motion transients,
  temporal dropouts and intermittent channels, synchronized EEG artifact bursts,
  flat/noisy/low-contact EEG channels, an alert center, and edge-triggered
  quality events in the session timeline.
- Searchable optical channel inspector with module/source/detector identity,
  separation and geometry state, temporal availability, intermittent-channel
  labels, click-to-select details, red/infrared ΔOD shape traces, photon counts,
  and mean-time/variance summaries.
- Static companion archive review: load a previous export directory, inspect
  metadata and the human-readable report, and populate Analysis, Channels,
  Geometry, Quality, and event views without hardware.
- Editable subject, operator, session-label, notes, and nominal-wavelength
  metadata persisted locally and included in machine/human exports.
- Local session export: compressed telemetry NPZ, channel metadata, events,
  machine-readable summary, SNIRF 1.1 TD-moment sidecar, and `report.md`.
  Events preserve UNIX observation time, active session time, and the original
  device/stream timestamp when present. Channel exports include probe-space
  source/detector endpoint positions when available.
- Explicit offline device workflow controls: initialize, tune, lasers on/off,
  and local SNIRF recording.
- Monochrome dark/light interface tokens: application chrome and data series are
  black/white neutral, while blue, green, amber, and red are reserved for
  info, success, warning, and error semantics.

## Screenshots

The interface is validated in dark and light themes across all seven pages: Live, Analysis, Channels, Geometry, Quality, Archive, and Settings. Images are organized under `screenshots/dark/` and `screenshots/light/`. The complete gallery also covers compact minimum-size layouts, event/artifact states, channel inspection, and a real synthetic acquisition → export → static archive-review round trip.

### Full-size application pages

| Dark theme                                                                                                 | Light theme                                                                                                   |
| ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| [![Live session in dark theme](screenshots/dark/live.png)](screenshots/dark/live.png)                      | [![Live session in light theme](screenshots/light/live.png)](screenshots/light/live.png)                      |
| [![Analysis in dark theme](screenshots/dark/analysis.png)](screenshots/dark/analysis.png)                  | [![Analysis in light theme](screenshots/light/analysis.png)](screenshots/light/analysis.png)                  |
| [![Optical channel inspector in dark theme](screenshots/dark/channels.png)](screenshots/dark/channels.png) | [![Optical channel inspector in light theme](screenshots/light/channels.png)](screenshots/light/channels.png) |
| [![Sensor-space geometry in dark theme](screenshots/dark/geometry.png)](screenshots/dark/geometry.png)     | [![Sensor-space geometry in light theme](screenshots/light/geometry.png)](screenshots/light/geometry.png)     |
| [![Quality diagnostics in dark theme](screenshots/dark/quality.png)](screenshots/dark/quality.png)         | [![Quality diagnostics in light theme](screenshots/light/quality.png)](screenshots/light/quality.png)         |
| [![Archive review in dark theme](screenshots/dark/archive.png)](screenshots/dark/archive.png)              | [![Archive review in light theme](screenshots/light/archive.png)](screenshots/light/archive.png)              |
| [![Settings and metadata in dark theme](screenshots/dark/settings.png)](screenshots/dark/settings.png)     | [![Settings and metadata in light theme](screenshots/light/settings.png)](screenshots/light/settings.png)     |

### Workflow-state captures

| Dark theme                                                                                                                  | Light theme                                                                                                                 |
| --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| [![Artifact quality review in dark theme](screenshots/dark/quality-artifact.png)](screenshots/dark/quality-artifact.png)    | [![Artifact quality review in light theme](screenshots/light/quality-artifact.png)](screenshots/light/quality-artifact.png) |
| [![Live event controls in dark theme](screenshots/dark/live-events.png)](screenshots/dark/live-events.png)                  | [![Live event controls in light theme](screenshots/light/live-events.png)](screenshots/light/live-events.png)               |
| [![Analysis event timeline in dark theme](screenshots/dark/analysis-events.png)](screenshots/dark/analysis-events.png)      | [![Analysis event timeline in light theme](screenshots/light/analysis-events.png)](screenshots/light/analysis-events.png)   |
| [![Loaded archive review in dark theme](screenshots/dark/archive-review.png)](screenshots/dark/archive-review.png)          | [![Loaded archive review in light theme](screenshots/light/archive-review.png)](screenshots/light/archive-review.png)       |
| [![Archived analysis trend and event review](screenshots/dark/analysis-archive.png)](screenshots/dark/analysis-archive.png) | [![Archived sensor-space geometry review](screenshots/dark/geometry-archive.png)](screenshots/dark/geometry-archive.png)    |

### Compact minimum-size layouts

| Dark theme                                                                                                                         | Light theme                                                                                                                           |
| ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| [![Compact live session in dark theme](screenshots/dark/live-compact.png)](screenshots/dark/live-compact.png)                      | [![Compact live session in light theme](screenshots/light/live-compact.png)](screenshots/light/live-compact.png)                      |
| [![Compact analysis in dark theme](screenshots/dark/analysis-compact.png)](screenshots/dark/analysis-compact.png)                  | [![Compact analysis in light theme](screenshots/light/analysis-compact.png)](screenshots/light/analysis-compact.png)                  |
| [![Compact optical channel inspector in dark theme](screenshots/dark/channels-compact.png)](screenshots/dark/channels-compact.png) | [![Compact optical channel inspector in light theme](screenshots/light/channels-compact.png)](screenshots/light/channels-compact.png) |
| [![Compact sensor-space geometry in dark theme](screenshots/dark/geometry-compact.png)](screenshots/dark/geometry-compact.png)     | [![Compact sensor-space geometry in light theme](screenshots/light/geometry-compact.png)](screenshots/light/geometry-compact.png)     |
| [![Compact quality diagnostics in dark theme](screenshots/dark/quality-compact.png)](screenshots/dark/quality-compact.png)         | [![Compact quality diagnostics in light theme](screenshots/light/quality-compact.png)](screenshots/light/quality-compact.png)         |
| [![Compact archive review in dark theme](screenshots/dark/archive-compact.png)](screenshots/dark/archive-compact.png)              | [![Compact archive review in light theme](screenshots/light/archive-compact.png)](screenshots/light/archive-compact.png)              |
| [![Compact settings and metadata in dark theme](screenshots/dark/settings-compact.png)](screenshots/dark/settings-compact.png)     | [![Compact settings and metadata in light theme](screenshots/light/settings-compact.png)](screenshots/light/settings-compact.png)     |

Regenerate the complete 38-image gallery offscreen:

```bash
uv run python scripts/capture_screenshots.py
```

## Scientific scope

This is an operator and research-software workstation, not a diagnostic
product. The live views visualize **TD-fNIRS moments and quality**. They do not
yet claim source localization or validated hemoglobin concentration estimation.
Long-separation and higher-order moments are generally more brain-sensitive,
while short-separation and lower-order moments are more scalp-sensitive; the UI
labels them accordingly rather than overclaiming. Artifact alerts are operator
quality cues and edge-triggered review annotations; they do not repair signals,
prove artifact origin, or classify physiology.

## Run

```bash
uv sync --group dev
uv run kernel-companion
```

The app starts in synthetic mode so the interface can be validated without a
headset. Open **Settings → Live Kernel hardware** to connect to a running
`kortex` service.

## Hardware requirements

1. Install Kernel's `kortex` acquisition driver and connect/boot the Flow or
   Flow-compatible device.
2. The SDK normally reads `/etc/kernel.com/kortex.json` on macOS/Linux or
   `C:\Program Files\Kortex\kortex.json` on Windows.
3. For the fully local workflow, use **Initialize offline**, **Tune**, and
   **Lasers on**. Always turn lasers off when finished.

## Validate

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
```

Run the smoke app offscreen:

```bash
QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
```

## References

- Kernel SDK: https://docs.kernel.com/docs/kernel-sdk-install
- Kernel SDK API: https://assets.kernel.com/docs/sdk.html
- Kernel Cognitive Aging dataset tooling: `../../../data`
