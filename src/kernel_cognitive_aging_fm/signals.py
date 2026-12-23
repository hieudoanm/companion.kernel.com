"""Optional integration with Kernel's official signal loader.

Importantly, planning windows does not download SNIRF files. Files are downloaded only when a
caller explicitly prepares or reads windows.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path


def _load_kernel_open_datasets():
    try:
        import kernel_open_datasets
    except ImportError as exc:
        raise ImportError(
            "signal support needs the official Kernel loader; install with "
            "`pip install 'kernel-cognitive-aging-fm[signals]'` or `uv sync --extra signals`"
        ) from exc
    return kernel_open_datasets


def plan_windows(
    task: str | Sequence[str],
    split: str | Sequence[str] | None,
    seconds: float,
    stride: float | None = None,
    events: Sequence[str] | None = None,
    channels: str = "shared",
    cache_dir: str | Path = "data/kernel-cache",
    skip: float = 0,
    normalize: str | None = None,
    per_block: bool = False,
) -> dict:
    """Return window counts and cache requirements without downloading any signals."""
    kod = _load_kernel_open_datasets()
    recordings = kod.load_recordings(
        "KernelCo/cognitive-aging", task=task, split=split, cache_dir=cache_dir
    )
    windows = recordings.windows(
        seconds=seconds,
        stride=stride,
        channels=channels,
        events=events,
        skip=skip,
        normalize=normalize,
        per_block=per_block,
    )
    return {
        "recordings": len(recordings),
        "participants": int(recordings.table["participant_id"].nunique()),
        "hours": round(float(recordings.table["duration"].sum() / 3600), 3),
        "remote_signal_gb": round(float(recordings.table["snirf_size"].sum() / 1e9), 3),
        "windows": len(windows),
        "window_shape_time_channel_wavelength_moment": list(windows.shape),
        "channels": int(len(windows.channels)),
        "prepared_cache_mb": round(windows.cache_size / 1e6, 1),
        "note": "planning only: no SNIRF signal files were downloaded",
    }
