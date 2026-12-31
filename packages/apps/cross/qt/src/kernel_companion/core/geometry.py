"""Sensor-space probe geometry and channel-composition helpers.

These helpers project optode/module coordinates for operator diagnostics. They
intentionally do not infer anatomy or cortical sources.
"""

from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

from kernel_companion.core.model import OpticalChannel

# Approximate normalized whole-head layout used only by the synthetic stream.
# Rows are broad coverage rows in probe space; they are not an anatomical atlas.
_SYNTHETIC_LAYOUT_XY: list[tuple[float, float]] = [
    (-0.66, 0.78),
    (-0.40, 0.82),
    (-0.13, 0.85),
    (0.13, 0.85),
    (0.40, 0.82),
    (0.66, 0.78),
    (-0.84, 0.30),
    (-0.50, 0.34),
    (-0.17, 0.37),
    (0.17, 0.37),
    (0.50, 0.34),
    (0.84, 0.30),
    (-0.84, -0.30),
    (-0.50, -0.34),
    (-0.17, -0.37),
    (0.17, -0.37),
    (0.50, -0.34),
    (0.84, -0.30),
    (-0.66, -0.78),
    (-0.40, -0.82),
    (-0.13, -0.85),
    (0.13, -0.85),
    (0.40, -0.82),
    (0.66, -0.78),
]


def synthetic_module_positions(modules: int = 24) -> dict[int, tuple[float, float, float]]:
    """Return deterministic synthetic module centers in millimetre-like probe space."""
    positions: dict[int, tuple[float, float, float]] = {}
    for module in range(modules):
        if module < len(_SYNTHETIC_LAYOUT_XY):
            x_norm, y_norm = _SYNTHETIC_LAYOUT_XY[module]
        else:
            # Deterministic fallback for unusual module counts beyond the built-in 24.
            fraction = (module + 0.5) / max(modules, 1)
            radius = 0.88 * math.sqrt(fraction)
            angle = module * 2.399963229728653
            x_norm = radius * math.cos(angle)
            y_norm = radius * math.sin(angle)
        x = x_norm * 65.0
        y = y_norm * 75.0
        z = 28.0 + 10.0 * max(0.0, 1.0 - x_norm * x_norm - y_norm * y_norm)
        positions[module] = (x, y, z)
    return positions


def _as_position(value) -> tuple[float, float, float] | None:
    if value is None:
        return None
    arr = np.asarray(value, dtype=float).reshape(-1)
    if len(arr) < 3 or not np.isfinite(arr[:3]).all():
        return None
    return (float(arr[0]), float(arr[1]), float(arr[2]))


def module_positions_from_channels(
    channels: list[OpticalChannel],
) -> dict[int, tuple[float, float, float]]:
    """Estimate module centers from positioned source/detector channel endpoints."""
    grouped: dict[int, list[np.ndarray]] = defaultdict(list)
    for channel in channels:
        source = _as_position(channel.source_position)
        detector = _as_position(channel.detector_position)
        if source is not None:
            grouped[channel.source_module].append(np.asarray(source, dtype=float))
        if detector is not None:
            grouped[channel.detector_module].append(np.asarray(detector, dtype=float))
    return {
        module: tuple(float(x) for x in np.mean(np.stack(values), axis=0))
        for module, values in grouped.items()
        if values
    }


def normalize_xy_positions(
    positions: dict[int, tuple[float, float, float]],
) -> dict[int, tuple[float, float]]:
    """Normalize x/y probe coordinates to approximately [-1, 1] while preserving aspect."""
    if not positions:
        return {}
    xy = {module: (float(pos[0]), float(pos[1])) for module, pos in positions.items()}
    xs = np.array([value[0] for value in xy.values()], dtype=float)
    ys = np.array([value[1] for value in xy.values()], dtype=float)
    cx = float(np.median(xs))
    cy = float(np.median(ys))
    scale = float(max(np.max(np.abs(xs - cx)), np.max(np.abs(ys - cy)), 1e-9))
    return {module: ((x - cx) / scale, (y - cy) / scale) for module, (x, y) in xy.items()}


def module_geometry_model(
    channels: list[OpticalChannel],
    latest_retained: np.ndarray | None = None,
    validity: np.ndarray | None = None,
) -> list[dict[str, object]]:
    """Build a QML-ready sensor-space module diagnostics model."""
    stats: dict[int, dict[str, float]] = defaultdict(
        lambda: {"channels": 0, "valid": 0, "long": 0, "separations": 0.0}
    )
    for index, channel in enumerate(channels):
        for module in {channel.source_module, channel.detector_module}:
            row = stats[module]
            row["channels"] += 1
            row["separations"] += float(channel.separation_mm)
            if channel.separation_mm >= 20.0:
                row["long"] += 1
            if validity is not None and index < len(validity) and bool(validity[index]):
                row["valid"] += 1

    measured = module_positions_from_channels(channels)
    normalized = normalize_xy_positions(measured)
    highest_module = max(stats, default=-1)
    fallback = normalize_xy_positions(synthetic_module_positions(max(24, highest_module + 1)))
    model = []
    for module in sorted(stats):
        row = stats[module]
        x, y = normalized.get(module, fallback.get(module, (0.0, 0.0)))
        quality = -1.0
        has_retained = latest_retained is not None and module < len(latest_retained)
        if has_retained:
            quality = float(latest_retained[module])
        active = bool(quality >= 0.0) if has_retained else bool(row["channels"] > 0)
        count = max(1, int(row["channels"]))
        model.append(
            {
                "module": int(module),
                "x": float(x),
                "y": float(y),
                "quality": float(max(0.0, min(1.0, quality))),
                "active": active,
                "positioned": module in normalized,
                "channels": int(row["channels"]),
                "validChannels": int(row["valid"]),
                "longChannels": int(row["long"]),
                "meanSeparation": float(row["separations"] / count),
            }
        )
    return model


def separation_histogram(channels: list[OpticalChannel]) -> list[dict[str, object]]:
    """Summarize source-detector separation classes for transparent channel review."""
    bins = [
        (0.0, 15.0, "0–15 mm", "short / scalp-sensitive"),
        (15.0, 25.0, "15–25 mm", "transitional"),
        (25.0, 35.0, "25–35 mm", "long"),
        (35.0, 45.0, "35–45 mm", "long"),
        (45.0, 61.0, "45–60 mm", "deepest supported"),
    ]
    total = max(1, len(channels))
    rows = []
    for lo, hi, label, detail in bins:
        count = sum(lo <= channel.separation_mm < hi for channel in channels)
        rows.append(
            {
                "label": label,
                "detail": detail,
                "count": int(count),
                "percent": float(count / total * 100.0),
            }
        )
    return rows
