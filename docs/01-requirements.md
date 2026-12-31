# 01 — Requirements

## Functional requirements

| ID    | Requirement                                                                                  | Status                                |
| ----- | -------------------------------------------------------------------------------------------- | ------------------------------------- |
| FR-1  | Acquire Kernel TD-fNIRS moments through the official SDK/kortex boundary                     | Implemented, hardware-hardening gated |
| FR-2  | Acquire integrated EEG and retained optical-quality channels                                 | Implemented                           |
| FR-3  | Provide deterministic Kernel-shaped synthetic telemetry without hardware                     | Implemented                           |
| FR-4  | Preserve optical, EEG, retained-quality, and event clocks separately                         | Implemented                           |
| FR-5  | Visualize live optical moments, EEG traces, coupling, module geometry, and quality           | Implemented                           |
| FR-6  | Support pause/resume, manual markers, quick markers, and Kernel task events                  | Implemented                           |
| FR-7  | Compute transparent optical quality, coupling, moment-response, and EEG spectral summaries   | Implemented                           |
| FR-8  | Detect synchronized optical/EEG artifact episodes and edge-triggered quality events          | Implemented                           |
| FR-9  | Inspect optical channels by source, detector, wavelength, moment, geometry, and availability | Implemented                           |
| FR-10 | Export compressed telemetry, metadata, channels, events, quality, reports, and SNIRF 1.1     | Implemented                           |
| FR-11 | Load static export archives for review without representing them as live playback            | Implemented                           |
| FR-12 | Provide dark/light themes, compact layouts, and deterministic screenshot generation          | Implemented                           |
| FR-13 | Deploy the static landing site to GitHub Pages                                               | Implemented                           |
| FR-14 | Preserve the original leakage-aware data toolkit under `packages/data`                       | Implemented                           |

## Non-functional requirements

| ID    | Requirement                                                                                            |
| ----- | ------------------------------------------------------------------------------------------------------ |
| NFR-1 | GUI remains responsive; SDK callbacks are cheap and blocking device/export work uses worker boundaries |
| NFR-2 | Acquisition, signal processing, geometry, quality, export, and QML remain separated                    |
| NFR-3 | Buffers are bounded and long sessions do not grow memory without limit                                 |
| NFR-4 | Synthetic streams are deterministic enough for tests and screenshots                                   |
| NFR-5 | Exports carry provenance, units, coordinate meaning, timing semantics, and interpretation warnings     |
| NFR-6 | Landing is a static export with no API routes or server runtime                                        |
| NFR-7 | Tests run headlessly through `QT_QPA_PLATFORM=offscreen`                                               |
| NFR-8 | No account, telemetry, cloud synchronization, or hidden network service is required                    |

## Constraints

- Python 3.12+ and PySide6/QtQuick for the desktop application.
- Next.js static export for the landing site.
- The original data toolkit remains isolated in `packages/data`.
- No large OpenNeuro downloads; only byte-capped manifests and small metadata
  caches are permitted.
- Scientific language must stay implementation-backed.
