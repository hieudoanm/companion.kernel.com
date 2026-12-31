"""Sensor-space geometry model tests."""

import numpy as np

from kernel_companion.core.geometry import (
    module_geometry_model,
    module_positions_from_channels,
    normalize_xy_positions,
    separation_histogram,
    synthetic_module_positions,
)
from kernel_companion.core.metrics import channel_validity
from kernel_companion.core.stream import SyntheticKernelStream


def test_synthetic_positions_and_module_geometry_model_are_normalized():
    stream = SyntheticKernelStream(modules=6, realtime=False, seed=4)
    assert all(channel.source_position is not None for channel in stream.channels)
    positions = module_positions_from_channels(stream.channels)
    assert set(positions) == set(range(6))
    normalized = normalize_xy_positions(positions)
    assert all(-1.0 <= x <= 1.0 and -1.0 <= y <= 1.0 for x, y in normalized.values())

    chunk = stream.read()
    validity = channel_validity(chunk.moments)
    model = module_geometry_model(stream.channels, chunk.retained[-1], validity)
    assert len(model) == 6
    assert all(row["channels"] > 0 for row in model)
    assert all(row["validChannels"] > 0 for row in model)
    assert all(row["positioned"] for row in model)
    assert any(row["longChannels"] > 0 for row in model)


def test_synthetic_layout_covers_requested_modules_deterministically():
    a = synthetic_module_positions(24)
    b = synthetic_module_positions(24)
    assert a == b
    assert len(a) == 24
    xs = [position[0] for position in a.values()]
    ys = [position[1] for position in a.values()]
    assert max(xs) - min(xs) > 80.0
    assert max(ys) - min(ys) > 100.0


def test_separation_histogram_covers_all_channels():
    stream = SyntheticKernelStream(modules=4, realtime=False, seed=4)
    rows = separation_histogram(stream.channels)
    assert sum(row["count"] for row in rows) == len(stream.channels)
    assert abs(sum(row["percent"] for row in rows) - 100.0) < 1e-9
    assert rows[0]["count"] > 0
    assert any(row["label"] == "25–35 mm" and row["count"] > 0 for row in rows)


def test_negative_retained_fraction_marks_module_inactive():
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=4)
    retained = np.zeros(48, dtype=np.float32)
    retained[0] = -1.0
    model = module_geometry_model(stream.channels, retained, None)
    row = next(item for item in model if item["module"] == 0)
    assert row["active"] is False
    assert row["quality"] == 0.0
