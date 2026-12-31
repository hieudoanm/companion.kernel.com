# Kernel Companion application specification

Kernel Companion is a local-first desktop workstation for Kernel Flow
time-domain fNIRS (TD-fNIRS) and integrated EEG telemetry. It is operator and
research software: the application makes acquisition state, measurement
geometry, quality, events, and portable session data inspectable without hiding
the native TD-fNIRS measurement model behind premature physiological labels.

This document is the product-level feature map and completion roadmap for the
desktop application. It distinguishes implemented software, the current
completion pass, and validation work that cannot honestly be completed without
physical hardware or external scientific validation.

## Product boundaries

Kernel Companion does:

- acquire or simulate Kernel-shaped TD-fNIRS moments and integrated EEG;
- visualize quality, geometry, events, and moment-domain change;
- expose transparent artifact and signal-integrity heuristics;
- control the local Kernel offline workflow through the official SDK;
- keep session data local and portable;
- document exactly what each display does and does not mean.

Kernel Companion does not currently claim:

- validated HbO/HbR concentration conversion;
- cortical or anatomical source localization;
- diagnostic biomarkers, clinical inference, or neurofeedback;
- automatic artifact correction or proof of artifact physiological origin;
- validation against physical Kernel Flow hardware until the hardware gate in
  the roadmap is completed with real equipment.

## Architecture

| Layer                       | Responsibility                                                                                                                             |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `core/stream.py`            | Hardware and synthetic acquisition boundary. SDK callbacks remain cheap; optical array conversion happens off callback threads.            |
| `core/model.py`             | Modality-aware telemetry chunks and events with independent optical, EEG, retained-quality, wall-clock, active-session, and device clocks. |
| `core/buffer.py`            | Bounded circular telemetry storage for live operation.                                                                                     |
| `core/metrics.py`           | Transparent optical-quality, moment-response, EEG spectral, and display-series calculations.                                               |
| `core/quality.py`           | Artifact, dropout, flat/noisy EEG channel, contact, and alert heuristics.                                                                  |
| `core/geometry.py`          | Sensor-space module layout, separation classes, and geometry models.                                                                       |
| `core/export.py`            | Local compressed telemetry archives, SNIRF sidecar orchestration, interoperable metadata, and human-readable reports.                      |
| `core/snirf.py`             | SNIRF 1.1 HDF5 writing for TD-fNIRS moment measurements, probe geometry, stim events, and EEG auxiliary channels.                          |
| `core/archive.py`           | Validation and reconstruction of companion export archives for static local review.                                                        |
| `core/channel_inspector.py` | Optical channel inventory, filtering, selection detail, availability, and dual-wavelength trace construction.                              |
| `controllers/session.py`    | GUI-thread state, non-blocking hardware/export worker boundary, events, review state, and QML-facing models.                               |
| `controllers/theme.py`      | Persistent dark/light design tokens.                                                                                                       |
| `qml/`                      | Live, Analysis, Channels, Geometry, Quality, Archive, and Settings pages plus reusable visualization components.                           |

Scientific and signal-processing logic belongs in Python core modules, not QML.
Potentially blocking kortex operations, file export, and archive loading must
not run on the GUI thread.

## Implemented feature inventory

### Acquisition and hardware

- Hardware-free deterministic synthetic telemetry shaped like Kernel Flow data.
- Live Kernel acquisition through the official `kernel_sdk` client and local
  `kortex` acquisition driver.
- Native Kernel moment arrays converted to `time × channel × wavelength ×
moment` without expensive work in SDK callbacks.
- Three TD-fNIRS moments at two wavelengths:
  - zeroth moment / photon count;
  - mean time of flight;
  - time-of-flight variance.
- Integrated 32-wide EEG array model with voltage and contact-quality fraction;
  unpopulated channels remain excluded.
- Retained-channel module-quality stream.
- Kernel task events preserve device/stream timestamps separately from UNIX
  observation time and active session time.
- Geometry-aware optical-channel construction from `get_flow_locs()` when
  hardware geometry is available, including source-detector separations up to
  60 mm and metre/millimetre scale inference.
- Non-blocking hardware operations:
  - connect/disconnect source switching;
  - initialize offline;
  - tune;
  - lasers on/off with an explicit off path and shutdown best-effort laser-off;
  - start/stop local offline SNIRF recording;
  - wait for the kortex-produced SNIRF artifact.

### Live session page

- Streaming/pause/reset controls and active acquisition elapsed time.
- Long-channel response, coupling, optical coverage, and EEG contact cards.
- Diverse long-separation red-wavelength ΔOD operator traces.
- Integrated EEG voltage traces.
- Sensor-space module coupling mini-map.
- Manual event marker entry and quick Rest/Task/Artifact markers.
- Optical sample counter.

### Analysis page

- Long-separation moment-response trend.
- Event overlays on the trend.
- Long/scalp-sensitive response summaries.
- Mean-time and variance shift summaries.
- Integrated EEG Welch 1–30 Hz relative band-power display.
- Event timeline with active-session timestamps and event source labels.
- Session inventory: optical channels, valid channels, sample counts, rates,
  long/short classes, event count, and last export path.

### Geometry page

- Sensor-space module geometry map.
- Synthetic deterministic probe-space positions for hardware-free development.
- SDK probe-coordinate projection when hardware positions are available.
- Click-to-inspect module summaries:
  - retained quality;
  - valid link count;
  - mean source-detector separation.
- Separation-class histogram for short, transitional, long, and deep-supported
  ranges.
- Explicit projection-only guardrail: positions are measurement geometry, not
  anatomy or source localization.

### Quality page

- Artifact-intensity trend across the session.
- Optical sudden-motion detection from multichannel zeroth-moment transients.
- Optical temporal data availability and intermittent-channel counts.
- EEG synchronized derivative-outlier burst detection.
- EEG flat-channel, noisy-channel, and low-contact channel counts.
- Transparent severity-labeled alert center.
- Edge-triggered `quality_alert` events inserted into the session timeline.
- Guardrail that alerts are review cues, not automatic rejection, correction,
  or diagnostic classification.

### Channels page

- Searchable and filterable optical channel inventory.
- Deterministic bounded QML model for high-count Kernel channel sets.
- Module/source/detector identity, separation, long/short class, geometry state,
  temporal availability, and valid/intermittent/invalid state columns.
- Module-number, query, separation-class, and quality-state filters.
- Click-to-select channel detail panel.
- Red/infrared normalized ΔOD shape traces for the selected channel.
- Photon-count, mean-time-shift, and variance-shift summaries in native Kernel
  moment units.
- Explicit guardrail that channel traces are inspection views, not hemoglobin
  conversion.

### Archive page

- Load a timestamped companion export directory by local path.
- Archive validation with actionable errors for missing, malformed, or
  inconsistent files.
- Static review without hardware, cloud services, or sample-accurate playback
  claims.
- Reconstructed archive metadata, sample/channel/event inventory, file list,
  and `report.md` preview.
- Archive events shown in the shared event timeline.
- Archived optical, EEG, retained-quality, geometry, quality, channel, and
  trend state populate the Analysis, Channels, Geometry, and Quality pages.
- Explicit return-to-synthetic-live path.
- Archive loading through the non-blocking controller worker boundary.

### Settings and session metadata

- Persistent dark/light appearance.
- Synthetic/live hardware source selection.
- Editable subject ID, operator, session label, notes, and nominal wavelengths.
- Metadata persisted locally and written into exports and SNIRF metadata.
- Offline device workflow controls and kortex recording controls.

### Session timing and events

- Manual markers aligned to active acquisition time.
- Pauses freeze active session time.
- Kernel task events preserve three timing concepts:
  - UNIX observation time;
  - active session time excluding pauses;
  - original device/stream timestamp when present.
- Event timeline, trend overlays, export, and source labels.
- Source switches and reset clear event/trend state consistently.

### Local export

Each export currently writes a timestamped local directory containing:

- `telemetry.npz` — compressed optical moments, EEG, retained quality,
  timestamps, channel keys, and probe-space endpoint positions;
- `channels.tsv` — source/detector module identities, separations, and endpoint
  coordinates;
- `events.json` — portable events with all supported time conventions;
- `summary.json` — machine-readable session metadata, acquisition inventory,
  format documentation, geometry status, and quality state;
- `session.snirf` — SNIRF 1.1 HDF5 TD-fNIRS moment export with measurement
  lists, probe positions, stim events, and EEG auxiliary channels when generation
  succeeds;
- `report.md` — human-readable acquisition, event, quality, file-inventory,
  and interpretation-boundary report.

### User experience and validation

- Persistent dark/light themes.
- Compact minimum-size layouts.
- Offscreen smoke mode.
- Reproducible offscreen screenshot capture script.
- Qt unit tests for acquisition boundaries, metrics, geometry, quality,
  channel inspection, archive round trips, controller behavior, export, SNIRF
  structure, and application shutdown behavior.
- GitHub Actions validation for the Qt app, landing site, and data toolkit.

## Completed local workstation completion pass

The following items constituted the feature-complete local workstation software
pass. They are now implemented and testable without claiming unavailable
hardware validation or unsupported physiology.

### 1. Standards-aware SNIRF export

**Status: implemented.**

**Goal:** write a SNIRF 1.1 HDF5 file beside the existing companion archive.

Required behavior:

- encode TD-fNIRS moment measurements as SNIRF raw time-domain moment amplitude
  (`dataType = 301`);
- preserve two nominal wavelengths and moment orders 0, 1, and 2;
- write probe source/detector positions in millimetres when available;
- map measurement list entries to source, detector, wavelength, moment order,
  and module indices;
- write event entries as SNIRF stim groups using active-session time;
- include metadata making the probe-space/non-anatomical coordinate boundary
  explicit;
- validate required HDF5 paths and measurement-list consistency in tests.

Important limitation: Kernel's own offline recording pipeline remains the
authoritative hardware SNIRF path. Companion SNIRF export is an interoperable
representation of the companion buffer, not a replacement for validating raw
kortex recordings.

### 2. Companion archive review

**Status: implemented.**

**Goal:** load a previously exported companion archive for local review.

Required behavior:

- load `telemetry.npz`, `channels.tsv`, `events.json`, and `summary.json` from
  a companion export directory;
- reconstruct channel metadata, optical moments, EEG, retained quality, and
  events;
- populate the existing Analysis, Geometry, Quality, and event views without
  connecting hardware;
- expose archive source/status, path, sample counts, and summary metadata;
- provide an explicit return-to-synthetic-live path;
- perform archive I/O through the controller worker boundary;
- handle malformed or incomplete archives with actionable errors.

Implemented scope limit: review is static archive review, not sample-accurate
real-time playback. It is intended for inspection and export validation.

### 3. Optical channel inspector

**Status: implemented.**

**Goal:** make individual optical measurement channels inspectable rather than
only aggregate quality visible.

Required behavior:

- searchable/filterable channel inventory;
- module, source, detector, separation, geometry-position, validity,
  availability, long/short class, and intermittent state columns;
- click-to-select a channel;
- selected-channel detail panel with identity and quality summary;
- selected-channel red/infrared photon-count or ΔOD trace visualization;
- mean-time and variance summary for the selected channel;
- deterministic ordering and bounded model size for UI performance;
- tests for filtering, selection, availability, and trace construction.

### 4. Session metadata and human-readable report

**Status: implemented.**

**Goal:** make exports understandable to people as well as machines.

Required behavior:

- editable subject ID, operator, session label, and notes in Settings;
- metadata included in `summary.json`, SNIRF metadata where appropriate, and
  export filenames or summary fields;
- local `report.md` generated with each export containing:
  - session/source/date/duration;
  - acquisition inventory;
  - event table;
  - quality/artifact summary;
  - geometry/separation summary;
  - export file inventory;
  - explicit scientific guardrails;
- no cloud upload or external service dependency.

### 5. Demo-ready documentation and screenshots

**Status: implemented.**

**Goal:** make the full application demonstrable from the repository.

Required behavior:

- document every page and workflow in the README or linked docs;
- capture dark/light full-size screenshots for every page;
- capture compact-layout screenshots for every page;
- capture event/artifact/quality states;
- capture channel-inspector and archive-review states;
- visually inspect generated screenshots before commit;
- keep screenshot generation reproducible through one script.

## Roadmap and completion gates

| Gate                        | Scope                                                                                     | Software completion criterion   | Validation gate                                                  |
| --------------------------- | ----------------------------------------------------------------------------------------- | ------------------------------- | ---------------------------------------------------------------- |
| G0 — foundation             | Synthetic/hardware acquisition boundary, live UI, exports, tests                          | Complete                        | Automated tests and smoke mode                                   |
| G1 — reviewability          | Events, acquisition inventory, geometry, quality alerts                                   | Complete                        | Automated tests plus screenshot review                           |
| G2 — interoperability       | SNIRF TD-moment export and machine/human metadata                                         | Complete                        | HDF5 structure tests plus automated pysnirf reference validation |
| G3 — local review           | Companion archive loading and channel-level inspection                                    | Complete                        | Synthetic archive round-trip tests and screenshot review         |
| G4 — hardware hardening     | Physical Flow/kortex validation, callback latency benchmark, hardware SNIRF comparison    | Requires physical hardware      | Cannot be completed in this environment                          |
| G5 — physiological analysis | Validated HbO/HbR conversion, artifact correction, optical tomography/source localization | Out of scope for current claims | Requires methods validation and external data                    |

G0, G1, G2, and G3 are implemented as local software features. G4 and G5 are
explicit validation/research gates and must not be described as complete merely
because the UI or export scaffolding exists.

## Remaining hardware-validation checklist

When a physical Kernel Flow headset and working kortex installation are
available, the next operator should perform and document:

1. connect, initialize offline, tune, lasers on/off, and shutdown laser-safety
   behavior;
2. SDK geometry extraction and unit inference against real `get_flow_locs()`;
3. callback-to-display latency and conversion-worker queue behavior;
4. retained-channel stream behavior across good and poor coupling;
5. offline recording start/stop/wait behavior and comparison of kortex SNIRF
   against Companion SNIRF export structure;
6. long-session memory use and circular-buffer behavior;
7. pause/resume/reset/source-switch timing consistency;
8. known hardware failure modes and actionable recovery copy.

## Scientific validation requirements before stronger claims

The following require methods development and validation outside this completion
pass:

- moment-to-HbO/HbR inversion or other physiological concentration estimation;
- motion-artifact correction rather than detection;
- separation/moment-weighted physiological inference;
- anatomical registration, optical tomography, or source localization;
- diagnostic, cognitive-aging, neurofeedback, or biomarker claims;
- real-time decoding performance claims.

Any future implementation of these capabilities must include validation data,
uncertainty estimates, leakage controls, and documentation of failure modes.
