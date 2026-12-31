# 06 — API specification

Kernel Companion does not expose a network API. Its stable internal boundaries
are Python interfaces and the Qt controller surface.

## Acquisition boundary

Stream implementations provide a non-blocking `read()` contract. Hardware and
synthetic implementations must return Kernel-shaped modality chunks and avoid
blocking the caller.

Hardware-specific SDK behavior belongs in `core/stream.py` or a dedicated
hardware module. SDK callbacks must remain cheap; array conversion and heavy
processing occur in the acquisition worker.

## Metrics and quality boundaries

- `core/metrics.py` computes optical quality/coupling, moment-response
  summaries, EEG spectral features, and acquisition inventory.
- `core/quality.py` converts telemetry windows and retention state into
  artifact, integrity, alert, and quality-event summaries.
- `core/channel_inspector.py` derives filterable channel inventory and selected
  channel summaries.
- These modules do not depend on QML.

## Controller surface

`controllers/session.py` exposes session state, page data, commands, and worker
operation results to QML. It is responsible for:

- source selection and hardware operations;
- pause/resume and active-time accounting;
- marker insertion and Kernel task event ingestion;
- export and archive-load orchestration;
- session metadata persistence;
- theme and screenshot-state support.

## File boundaries

- `core/export.py` writes local session archives and reports.
- `core/snirf.py` writes and validates SNIRF output.
- `core/archive.py` reads static exports for review and reports completeness or
  consistency problems.
