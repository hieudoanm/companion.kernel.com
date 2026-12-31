# 02 — Features

## Desktop workstation

### Acquisition

- Official Kernel SDK integration through `KernelFlowStream`.
- Hardware-shaped synthetic stream with TD-fNIRS moments, EEG, retained-channel
  quality, deterministic artifacts, and task events.
- Source controls for connect, initialize offline, tune, laser on/off,
  recording start/stop, pause/resume, and export.
- Non-blocking worker boundary for potentially blocking kortex operations.

### Live monitoring

- Optical moment traces at two wavelengths.
- Integrated EEG traces and relative band-power bars.
- Module coupling and sensor-space geometry summary.
- Session clock that excludes paused time.
- Manual, Rest, Task, and Artifact quick markers.

### Analysis

- Optical quality and coupling summaries.
- Long/short source-detector separation classes.
- Moment-response trend with event overlays.
- EEG spectral summaries and artifact-aware quality context.
- Event timeline preserving UNIX, active-session, and device timestamps.

### Channel inspection

- Searchable and filterable optical-channel inventory.
- Source/detector positions, separation, module, wavelength mapping, retention,
  availability, and intermittent state.
- Selected-channel red/infrared ΔOD inspection traces.
- Photon-count, mean-time, and variance summaries for the three Kernel moments.

### Geometry

- Deterministic 24-module probe layout.
- Hardware optode locations read through `get_flow_locs()` when available.
- Module retention, valid links, mean separation, and separation histogram.
- Explicit projection-only warning; no anatomical registration or cortical
  source-localization claim.

### Quality

- Optical motion transients and availability diagnostics.
- Intermittent optical-channel detection.
- EEG derivative-outlier bursts, flat/noisy channels, and low-contact state.
- Alert center and artifact-intensity trend.
- Edge-triggered quality events in the session timeline.

### Archive and export

- Compressed telemetry arrays and TSV/JSON metadata.
- Human-readable export report.
- SNIRF 1.1 export with TD-fNIRS moments encoded as `dataType = 301` at two
  nominal wavelengths, probe geometry, measurement lists, stim events, and EEG
  auxiliary channels.
- Static archive completeness/consistency validation and review.
- No false live-playback semantics.

## Landing site

- Responsive product and research-workstation overview.
- Platform, workflow, metrics, architecture, demo, scientific-guardrail, and
  roadmap sections.
- Theme-aware Tailwind/daisyUI presentation shared with sibling companion
  repositories.
- Static export for GitHub Pages with no runtime backend.

## Data toolkit

The original Kernel Cognitive Aging package remains in `packages/data` with
leakage-aware benchmarking and dataset utilities. It is intentionally separate
from acquisition and desktop visualization.
