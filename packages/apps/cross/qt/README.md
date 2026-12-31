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


## Screenshots

The interface is validated in dark and light themes across all seven pages: Live, Analysis, Channels, Geometry, Quality, Archive, and Settings. The complete gallery also covers compact minimum-size layouts, event/artifact states, channel inspection, and a real synthetic acquisition → export → static archive-review round trip.

### Full-size application pages

| Dark theme | Light theme |
| --- | --- |
| [![Live session in dark theme](screenshots/live-dark.png)](screenshots/live-dark.png) | [![Live session in light theme](screenshots/live-light.png)](screenshots/live-light.png) |
| [![Analysis in dark theme](screenshots/analysis-dark.png)](screenshots/analysis-dark.png) | [![Analysis in light theme](screenshots/analysis-light.png)](screenshots/analysis-light.png) |
| [![Optical channel inspector in dark theme](screenshots/channels-dark.png)](screenshots/channels-dark.png) | [![Optical channel inspector in light theme](screenshots/channels-light.png)](screenshots/channels-light.png) |
| [![Sensor-space geometry in dark theme](screenshots/geometry-dark.png)](screenshots/geometry-dark.png) | [![Sensor-space geometry in light theme](screenshots/geometry-light.png)](screenshots/geometry-light.png) |
| [![Quality diagnostics in dark theme](screenshots/quality-dark.png)](screenshots/quality-dark.png) | [![Quality diagnostics in light theme](screenshots/quality-light.png)](screenshots/quality-light.png) |
| [![Archive review in dark theme](screenshots/archive-dark.png)](screenshots/archive-dark.png) | [![Archive review in light theme](screenshots/archive-light.png)](screenshots/archive-light.png) |
| [![Settings and metadata in dark theme](screenshots/settings-dark.png)](screenshots/settings-dark.png) | [![Settings and metadata in light theme](screenshots/settings-light.png)](screenshots/settings-light.png) |

### Workflow-state captures

| Dark theme | Light theme |
| --- | --- |
| [![Artifact quality review in dark theme](screenshots/quality-artifact-dark.png)](screenshots/quality-artifact-dark.png) | [![Artifact quality review in light theme](screenshots/quality-artifact-light.png)](screenshots/quality-artifact-light.png) |
| [![Live event controls in dark theme](screenshots/live-events-dark.png)](screenshots/live-events-dark.png) | [![Live event controls in light theme](screenshots/live-events-light.png)](screenshots/live-events-light.png) |
| [![Analysis event timeline in dark theme](screenshots/analysis-events-dark.png)](screenshots/analysis-events-dark.png) | [![Analysis event timeline in light theme](screenshots/analysis-events-light.png)](screenshots/analysis-events-light.png) |
| [![Loaded archive review in dark theme](screenshots/archive-review-dark.png)](screenshots/archive-review-dark.png) | [![Loaded archive review in light theme](screenshots/archive-review-light.png)](screenshots/archive-review-light.png) |
| [![Archived analysis trend and event review](screenshots/analysis-archive-dark.png)](screenshots/analysis-archive-dark.png) | [![Archived sensor-space geometry review](screenshots/geometry-archive-dark.png)](screenshots/geometry-archive-dark.png) |

### Compact minimum-size layouts

| Dark theme | Light theme |
| --- | --- |
| [![Compact live session in dark theme](screenshots/live-compact-dark.png)](screenshots/live-compact-dark.png) | [![Compact live session in light theme](screenshots/live-compact-light.png)](screenshots/live-compact-light.png) |
| [![Compact analysis in dark theme](screenshots/analysis-compact-dark.png)](screenshots/analysis-compact-dark.png) | [![Compact analysis in light theme](screenshots/analysis-compact-light.png)](screenshots/analysis-compact-light.png) |
| [![Compact optical channel inspector in dark theme](screenshots/channels-compact-dark.png)](screenshots/channels-compact-dark.png) | [![Compact optical channel inspector in light theme](screenshots/channels-compact-light.png)](screenshots/channels-compact-light.png) |
| [![Compact sensor-space geometry in dark theme](screenshots/geometry-compact-dark.png)](screenshots/geometry-compact-dark.png) | [![Compact sensor-space geometry in light theme](screenshots/geometry-compact-light.png)](screenshots/geometry-compact-light.png) |
| [![Compact quality diagnostics in dark theme](screenshots/quality-compact-dark.png)](screenshots/quality-compact-dark.png) | [![Compact quality diagnostics in light theme](screenshots/quality-compact-light.png)](screenshots/quality-compact-light.png) |
| [![Compact archive review in dark theme](screenshots/archive-compact-dark.png)](screenshots/archive-compact-dark.png) | [![Compact archive review in light theme](screenshots/archive-compact-light.png)](screenshots/archive-compact-light.png) |
| [![Compact settings and metadata in dark theme](screenshots/settings-compact-dark.png)](screenshots/settings-compact-dark.png) | [![Compact settings and metadata in light theme](screenshots/settings-compact-light.png)](screenshots/settings-compact-light.png) |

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
