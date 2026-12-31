# 12 — Operations

## Start the desktop application

```bash
cd packages/apps/cross/qt
uv sync --group dev
uv run kernel-companion
```

Run smoke validation offscreen:

```bash
QT_QPA_PLATFORM=offscreen uv run python -m kernel_companion --smoke
```

Regenerate screenshots:

```bash
uv run python scripts/capture_screenshots.py
```

## Hardware workflow

1. Start the local kortex driver and connect the Kernel Flow system.
2. Choose the hardware source in Settings.
3. Connect, initialize offline, tune, and enable lasers explicitly.
4. Watch retention, coupling, quality alerts, and acquisition inventory before
   interpreting signal trends.
5. Use markers or task events to preserve experiment timing.
6. Stop recording and export locally.

Kernel operations can block or fail independently of the GUI. Inspect controller
status messages and kortex state before repeating operations.

## Archive review

Open a static export archive through the Archive page. Review validates file
completeness and consistency and populates analysis/geometry context without
pretending the archived data is live.

## Troubleshooting

- Empty hardware telemetry: verify kortex, device connection, initialization,
  tuning, and laser state.
- Poor optical quality: inspect retention, coupling, separation classes, and
  intermittent channels before changing analysis code.
- EEG artifacts: inspect flat/noisy/low-contact channels and synchronized
  artifact bursts.
- Export validation failure: read the human-readable report and archive
  consistency messages; do not assume partial data is scientifically usable.
