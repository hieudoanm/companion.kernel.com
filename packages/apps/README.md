# packages/apps — Kernel Companion applications

User-facing application packages for Kernel Companion, organized by platform
family. Application shells should stay thin: acquisition, signal processing,
quality detection, geometry, export, SNIRF interoperability, and archive logic
belong in reusable Python core modules rather than in UI code.

| Path               | Platform family        | Status |
| ------------------ | ---------------------- | ------ |
| [`cross/`](cross/) | Cross-platform desktop | Active |

## Product contract every shell must keep

- **Local-first** — no cloud account, telemetry, hidden synchronization, or
  required proprietary analysis service.
- **Honest science** — TD-fNIRS moment displays and EEG summaries are
  transparent acquisition/quality evidence, not validated HbO/HbR,
  diagnoses, biomarkers, cortical source localization, artifact correction,
  or neurofeedback.
- **Hardware-shaped acquisition** — live Kernel SDK/kortex input and synthetic
  telemetry implement the same non-blocking `read()` acquisition boundary.
- **Quality before interpretation** — coupling, retention, availability,
  intermittent channels, EEG contact, flat/noisy channels, and artifact state
  remain visible beside any trend.
- **Portable provenance** — sessions export compressed arrays, metadata,
  complete event timing, human-readable reports, SNIRF 1.1 files, and static
  reviewable archives.

New platform shells belong in a `<platform-family>/` directory here and must
reuse the scientific core rather than duplicating signal logic in presentation
code.

## See also

- [`cross/qt/`](cross/qt/) — primary PySide6/QtQuick desktop workstation
- [`../../docs/04-architecture.md`](../../docs/04-architecture.md) — layering
  and process boundaries
- [`../../docs/13-research-appendix.md`](../../docs/13-research-appendix.md) —
  scientific interpretation boundaries
