# 04 — Architecture

## Repository layout

```text
companion.kernel.com/
├── .github/                 # ownership, community files, templates, CI
├── .husky/                  # commit-msg and pre-commit hooks
├── assets/                  # canonical branding vectors and generated rasters
├── docs/                    # numbered documentation series
├── packages/
│   ├── apps/cross/qt/       # PySide6 + QtQuick desktop application
│   ├── data/                # leakage-aware cognitive-aging/data toolkit
│   └── landing/             # static Next.js landing site
└── scripts/                 # development, install, and verification helpers
```

## Desktop layering

```text
kernel_sdk / synthetic source
          │
          ▼
core/stream.py  ── cheap SDK callbacks ──► acquisition worker
          │
          ▼
core/model.py / core/buffer.py
          │
          ├──► core/metrics.py      (optical/EEG summaries)
          ├──► core/quality.py      (artifact and integrity state)
          ├──► core/geometry.py     (sensor-space positions)
          ├──► core/channel_inspector.py
          └──► core/export.py / core/snirf.py / core/archive.py
                              │
                              ▼
              controllers/session.py (QObject bridge)
                              │
                              ▼
                    qml/ pages and components
```

## Key boundaries

- `core/stream.py` owns acquisition and hardware-specific behavior.
- `core/model.py` preserves asynchronous modality clocks and event timestamps.
- `core/metrics.py`, `core/quality.py`, and `core/channel_inspector.py` are
  Python-side computation layers; QML does not implement scientific logic.
- `controllers/session.py` owns GUI-thread state and delegates blocking work
  behind worker boundaries.
- `qml/` owns rendering and interaction only.

## Frontend architecture

The landing is a static-export Next.js application. Tailwind CSS utilities and
daisyUI themes provide the shared companion-repository visual system. Static
content lives in typed React arrays and page sections; no runtime API exists.
