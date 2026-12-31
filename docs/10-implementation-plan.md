# 10 — Implementation plan

## Completed foundation

- Repository restructured as a monorepo.
- Kernel-shaped synthetic and SDK acquisition boundaries.
- Live, Analysis, Settings, Geometry, Quality, Channels, and Archive pages.
- Pause-aware session timing and event timeline.
- Artifact and data-integrity monitoring.
- Sensor-space geometry diagnostics.
- Optical-channel inspector.
- Local compressed exports and human-readable reports.
- SNIRF 1.1 export and validation.
- Static archive review.
- Dark/light themes and deterministic screenshot gallery.
- Static GitHub Pages landing.
- Repository community/configuration structure shared with sibling projects.

## Near-term hardening

1. Validate callback-to-display latency and stream timing against real Kernel
   Flow hardware and kortex.
2. Exercise long-running recordings, disconnect/reconnect behavior, laser-state
   transitions, and SNIRF recording handoff.
3. Add hardware-specific fixtures for malformed or partial `get_flow_locs()`
   responses.
4. Expand archive-review tests around imperfect real exports.
5. Keep screenshots and docs synchronized as UI behavior evolves.

## Gated research work

The following must not be claimed until implemented and validated:

- validated HbO/HbR conversion;
- artifact correction rather than detection;
- cortical source localization or anatomical registration;
- neurofeedback or closed-loop intervention;
- diagnostic, cognitive-aging, or clinical biomarkers;
- vendor-validated performance equivalence.

## Longer-term direction

- Reproducible hardware benchmark reports.
- Notebook-friendly export examples.
- Interoperability fixtures for external TD-fNIRS/EEG tools.
- Optional privacy-preserving local analysis workflows, only with explicit
  provenance and validation.
