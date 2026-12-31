"""Acquisition-boundary tests."""

import threading
import time

import numpy as np

from kernel_companion.core.stream import (
    KernelFlowStream,
    SyntheticKernelStream,
    canonical_index,
    fallback_short_channels,
    geometry_channels,
)


def test_synthetic_stream_kernel_shapes_and_determinism():
    a = SyntheticKernelStream(modules=4, realtime=False, seed=3).read()
    b = SyntheticKernelStream(modules=4, realtime=False, seed=3).read()
    channels = len(SyntheticKernelStream(modules=4, realtime=False).channels)
    assert a.moments.shape[1:] == (channels, 2, 3)
    assert a.eeg.shape[1:] == (32, 2)
    assert a.retained.shape[1] == 48
    np.testing.assert_allclose(a.moments, b.moments)
    np.testing.assert_allclose(a.eeg, b.eeg)


def test_kernel_moment_conversion_selects_geometry_channels():
    channels = fallback_short_channels([0])
    stream = object.__new__(KernelFlowStream)
    stream.channels = channels
    stream._indices = np.array(
        [
            canonical_index(c.source_module, c.source_id, c.detector_module, c.detector_id)
            for c in channels
        ]
    )
    data = np.full((2, 3, 2, 48, 3, 48, 6), -np.inf, dtype=np.float32)
    data[:, :, :, 0, :, 0, :] = 7.0
    out = stream._convert_moments(data)
    assert out.shape == (2, len(channels), 2, 3)
    assert np.all(np.isfinite(out))


def test_geometry_channels_infers_metres_and_filters_separation():
    locs = {
        "sources": {
            0: np.array([[0.0, 0.0, 0.0], [0.1, 0.0, 0.0], [0.2, 0.0, 0.0]]),
            1: np.array([[0.04, 0.0, 0.0], [0.14, 0.0, 0.0], [0.24, 0.0, 0.0]]),
        },
        "detectors": {
            0: np.array([[0.01, 0.0, 0.0]] + [[0.5, 0.0, 0.0]] * 5),
            1: np.array([[0.05, 0.0, 0.0]] + [[0.6, 0.0, 0.0]] * 5),
        },
    }
    channels = geometry_channels(locs)
    assert channels
    assert all(channel.separation_mm <= 60.0 for channel in channels)
    assert any(25.0 <= channel.separation_mm <= 55.0 for channel in channels)
    assert all(channel.source_position is not None for channel in channels)
    assert all(channel.detector_position is not None for channel in channels)
    assert max(channel.source_position[0] for channel in channels) > 10.0


def test_kernel_task_events_keep_device_time_separate_from_observed_wall_time():
    stream = object.__new__(KernelFlowStream)
    stream.channels = []
    stream._pending = []
    stream._lock = threading.Lock()
    before = time.time()
    stream._on_task([42.25], {"events": ["task_onset"], "values": ["go"]})
    after = time.time()
    chunk = stream.read()
    assert len(chunk.events) == 1
    event = chunk.events[0]
    assert event.name == "task_onset"
    assert event.value == "go"
    assert event.source == "kernel_task"
    assert event.stream_timestamp == 42.25
    assert before <= event.timestamp <= after
    assert event.session_time is None
