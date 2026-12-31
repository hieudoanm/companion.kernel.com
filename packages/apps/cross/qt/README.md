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
- Local session export: compressed telemetry NPZ, channel metadata, events,
  and a machine-readable summary including acquisition-quality state. Events preserve UNIX observation time,
  active session time, and the original device/stream timestamp when present.
  Channel exports include probe-space source/detector endpoint positions when available.
- Explicit offline device workflow controls: initialize, tune, lasers on/off,
  and local SNIRF recording.


## Screenshots

The interface is validated in dark and light themes across the Live, Analysis,
Geometry, Quality, and Settings pages. These images are generated from hardware-free synthetic
Kernel-shaped telemetry.

| Dark theme | Light theme |
| --- | --- |
| [![Live session in dark theme](screenshots/live-dark.png)](screenshots/live-dark.png) | [![Live session in light theme](screenshots/live-light.png)](screenshots/live-light.png) |
| [![Analysis in dark theme](screenshots/analysis-dark.png)](screenshots/analysis-dark.png) | [![Analysis in light theme](screenshots/analysis-light.png)](screenshots/analysis-light.png) |
| [![Sensor-space geometry in dark theme](screenshots/geometry-dark.png)](screenshots/geometry-dark.png) | [![Sensor-space geometry in light theme](screenshots/geometry-light.png)](screenshots/geometry-light.png) |
| [![Quality diagnostics in dark theme](screenshots/quality-dark.png)](screenshots/quality-dark.png) | [![Quality diagnostics in light theme](screenshots/quality-light.png)](screenshots/quality-light.png) |
| [![Settings in dark theme](screenshots/settings-dark.png)](screenshots/settings-dark.png) | [![Settings in light theme](screenshots/settings-light.png)](screenshots/settings-light.png) |

Artifact-alert and quality-trend captures:

| Dark theme | Light theme |
| --- | --- |
| [![Artifact quality review in dark theme](screenshots/quality-artifact-dark.png)](screenshots/quality-artifact-dark.png) | [![Artifact quality review in light theme](screenshots/quality-artifact-light.png)](screenshots/quality-artifact-light.png) |

Event timeline, quick-marker, and trend-overlay captures:

| Dark theme | Light theme |
| --- | --- |
| [![Live event controls in dark theme](screenshots/live-events-dark.png)](screenshots/live-events-dark.png) | [![Live event controls in light theme](screenshots/live-events-light.png)](screenshots/live-events-light.png) |
| [![Analysis event timeline in dark theme](screenshots/analysis-events-dark.png)](screenshots/analysis-events-dark.png) | [![Analysis event timeline in light theme](screenshots/analysis-events-light.png)](screenshots/analysis-events-light.png) |

Compact minimum-size layouts:

| Compact live session | Compact analysis |
| --- | --- |
| [![Compact live session in dark theme](screenshots/live-compact-dark.png)](screenshots/live-compact-dark.png) | [![Compact analysis in light theme](screenshots/analysis-compact-light.png)](screenshots/analysis-compact-light.png) |

| Compact geometry, dark | Compact geometry, light |
| --- | --- |
| [![Compact geometry in dark theme](screenshots/geometry-compact-dark.png)](screenshots/geometry-compact-dark.png) | [![Compact geometry in light theme](screenshots/geometry-compact-light.png)](screenshots/geometry-compact-light.png) |
| [![Compact quality diagnostics in dark theme](screenshots/quality-compact-dark.png)](screenshots/quality-compact-dark.png) | [![Compact quality diagnostics in light theme](screenshots/quality-compact-light.png)](screenshots/quality-compact-light.png) |

Regenerate the gallery offscreen:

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
