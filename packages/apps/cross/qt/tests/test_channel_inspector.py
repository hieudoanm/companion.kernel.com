"""Optical channel inventory and detail tests."""

import numpy as np

from kernel_companion.core.channel_inspector import (
    build_channel_inventory,
    channel_detail,
    filter_channel_inventory,
)
from kernel_companion.core.model import concatenate_chunks
from kernel_companion.core.stream import SyntheticKernelStream


def synthetic_window(modules=3, chunks=5):
    stream = SyntheticKernelStream(modules=modules, realtime=False, seed=12)
    parts = [stream.read() for _ in range(chunks)]
    merged = concatenate_chunks(parts, len(stream.channels))
    return stream.channels, merged.moments


def test_inventory_rows_include_identity_geometry_availability_and_state():
    channels, moments = synthetic_window()
    rows = build_channel_inventory(moments, channels)
    assert len(rows) == len(channels)
    assert rows[0]["index"] == 0
    assert "M00" in rows[0]["identity"]
    assert rows[0]["separationClass"] == "short"
    assert rows[0]["positioned"]
    assert 0.0 <= rows[0]["availability"] <= 100.0
    assert rows[0]["state"] in {"valid", "intermittent", "invalid"}
    long_rows = [row for row in rows if row["separationClass"] == "long"]
    assert long_rows
    assert long_rows[0]["separation"] >= 20.0


def test_inventory_filtering_is_deterministic_and_bounded():
    channels, moments = synthetic_window()
    rows = build_channel_inventory(moments, channels)
    long_rows = filter_channel_inventory(rows, separation_class="long")
    assert long_rows
    assert all(row["separationClass"] == "long" for row in long_rows)
    module_rows = filter_channel_inventory(rows, module=1)
    assert module_rows
    assert all(1 in (row["sourceModule"], row["detectorModule"]) for row in module_rows)
    query_rows = filter_channel_inventory(rows, query="s1 long")
    assert query_rows
    assert all(row["source"] == 1 and row["separationClass"] == "long" for row in query_rows)
    bounded = filter_channel_inventory(rows, limit=7)
    assert len(bounded) == 7
    assert [row["index"] for row in bounded] == sorted(row["index"] for row in bounded)


def test_channel_detail_returns_dual_wavelength_traces_and_moment_summaries():
    channels, moments = synthetic_window()
    index = next(i for i, channel in enumerate(channels) if channel.separation_mm >= 20.0)
    detail = channel_detail(moments, channels, index)
    assert detail["index"] == index
    assert len(detail["redSeries"]) == min(180, len(moments))
    assert len(detail["infraredSeries"]) == len(detail["redSeries"])
    assert all(0.0 <= value <= 100.0 for value in detail["redSeries"])
    assert detail["redCount"] > 0.0
    assert detail["infraredCount"] > 0.0
    assert detail["redMeanTime"] > 0.0
    assert np.isfinite(detail["redMeanShift"])
    assert np.isfinite(detail["infraredVarianceShift"])
    assert "available" in detail["summaryText"]


def test_channel_detail_handles_missing_data_without_nan_display_values():
    channels, moments = synthetic_window()
    moments = moments.copy()
    moments[:, 0, :, :] = -np.inf
    detail = channel_detail(moments, channels, 0)
    assert detail["availability"] == 0.0
    assert detail["state"] == "invalid"
    assert all(value == 50.0 for value in detail["redSeries"])
    assert detail["redCount"] == 0.0
