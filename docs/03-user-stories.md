# 03 — User stories

## Kernel hardware engineer

> “I need to know whether kortex, laser state, retention, and stream timing are
> behaving before trusting a recording.”

- AC-1: Connect, initialize offline, tune, and control lasers through explicit
  non-blocking actions.
- AC-2: Inspect retained-channel quality, optical availability, module coupling,
  and acquisition inventory while streaming.
- AC-3: Export metadata that identifies hardware/synthetic provenance and the
  active timing model.

## Neuroimaging researcher

> “I need portable optical and EEG recordings with geometry, events, and quality
> context preserved.”

- AC-1: Events include UNIX observation time, active acquisition time, and
  original device/stream time when available.
- AC-2: `channels.tsv` includes source-detector positions, separations, module,
  wavelength, long/short class, and availability fields.
- AC-3: SNIRF output validates structurally and preserves moments rather than
  pretending they are validated hemoglobin concentrations.

## Maintainer or reviewer

> “I need to develop and verify the workstation without access to hardware.”

- AC-1: Synthetic mode starts without Kernel hardware or kortex.
- AC-2: `uv run pytest` and offscreen smoke tests pass headlessly.
- AC-3: `uv run python scripts/capture_screenshots.py` regenerates deterministic
  gallery images.

## Data scientist

> “I need the desktop export boundary to remain separate from the research
> benchmarking toolkit.”

- AC-1: Desktop exports are self-contained and documented.
- AC-2: `packages/data` can be tested independently.
- AC-3: No workflow silently downloads the full OpenNeuro dataset.
