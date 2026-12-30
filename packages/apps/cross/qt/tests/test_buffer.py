"""Circular telemetry buffer tests."""

import numpy as np

from kernel_companion.core.buffer import CircularSeries, TelemetryBuffer
from kernel_companion.core.model import TelemetryChunk


def test_circular_series_preserves_latest_order():
    series = CircularSeries(5, (2,))
    series.append(np.arange(7, dtype=float), np.arange(14, dtype=float).reshape(7, 2))
    ts, data = series.ordered(5)
    np.testing.assert_array_equal(ts, np.array([2, 3, 4, 5, 6], dtype=float))
    assert data.shape == (5, 2)
    assert data[-1, 0] == 12


def test_telemetry_buffer_appends_modalities():
    buf = TelemetryBuffer(2, optical_capacity=4, eeg_capacity=8)
    chunk = TelemetryChunk(
        optical_timestamps=np.array([0.0, 1.0]),
        moments=np.ones((2, 2, 2, 3), dtype=np.float32),
        eeg_timestamps=np.array([0.0, 0.5, 1.0]),
        eeg=np.ones((3, 32, 2), dtype=np.float32),
    )
    buf.append(chunk)
    assert buf.samples_written == 2
    assert buf.eeg_samples_written == 3
    ts, moments = buf.optical_window()
    assert len(ts) == 2
    assert moments.shape == (2, 2, 2, 3)
