"""Metric and visualization-data tests."""

import numpy as np

from kernel_companion.core.metrics import (
    delta_optical_density,
    eeg_band_summary,
    eeg_display_series,
    estimate_sampling_rate,
    optical_display_series,
    summarize_optics,
)
from kernel_companion.core.stream import MOMENT_SUM, SyntheticKernelStream


def test_delta_optical_density_uses_baseline_ratio():
    window = np.zeros((8, 1, 2, 3), dtype=np.float32)
    window[:, :, :, MOMENT_SUM] = 100.0
    window[-1, 0, 0, MOMENT_SUM] = 50.0
    delta = delta_optical_density(window)
    assert delta[0, 0, 0] < 1e-5
    assert delta[-1, 0, 0] > 0.29


def test_optical_summary_and_display_series_are_bounded():
    stream = SyntheticKernelStream(modules=4, realtime=False, seed=5)
    chunks = [stream.read() for _ in range(4)]
    window = np.concatenate([chunk.moments for chunk in chunks], axis=0)
    retained = chunks[-1].retained
    summary = summarize_optics(window, stream.channels, retained)
    assert 0 <= summary.optical_quality <= 100
    assert 0 <= summary.long_response <= 100
    assert summary.valid_channels > 0
    series = optical_display_series(window, stream.channels)
    assert series
    assert all(min(row) >= -1 and max(row) <= 1 for row in series)


def test_eeg_band_summary_and_display_series():
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=5)
    chunks = [stream.read() for _ in range(6)]
    eeg = np.concatenate([chunk.eeg for chunk in chunks], axis=0)
    bands = eeg_band_summary(eeg, sampling_rate=500.0)
    assert {row["name"] for row in bands} == {"delta", "theta", "alpha", "beta"}
    assert all(0.0 <= row["value"] <= 100.0 for row in bands)
    assert sum(row["value"] for row in bands) <= 101.0
    series = eeg_display_series(eeg)
    assert len(series) == 8


def test_estimate_sampling_rate():
    ts = np.arange(1000) / 500.0
    assert abs(estimate_sampling_rate(ts) - 500.0) < 1e-6
