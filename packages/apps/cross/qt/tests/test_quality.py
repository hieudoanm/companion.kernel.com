"""Artifact and signal-integrity heuristic tests."""

import numpy as np

from kernel_companion.core.quality import (
    build_quality_report,
    eeg_artifact_metrics,
    optical_integrity_metrics,
    optical_motion_metrics,
)
from kernel_companion.core.stream import MOMENT_SUM, SyntheticKernelStream


def optical_window(samples: int = 80, channels: int = 6) -> np.ndarray:
    window = np.full((samples, channels, 2, 3), 1000.0, dtype=np.float32)
    window[:, :, :, MOMENT_SUM] = 1000.0
    return window


def test_optical_motion_step_is_flagged_without_dropout_confusion():
    window = optical_window()
    window[-6:, :, :, MOMENT_SUM] *= 1.18
    series, intensity, burden = optical_motion_metrics(window)
    assert len(series) == len(window)
    assert intensity > 65.0
    assert burden > 0.0
    availability, intermittent = optical_integrity_metrics(window)
    assert availability == 100.0
    assert intermittent == 0
    report = build_quality_report(window, np.empty((0, 32, 2), dtype=np.float32))
    assert any(alert["title"] == "Optical motion artifact" for alert in report.alerts)


def test_optical_intermittent_channels_reduce_availability():
    window = optical_window()
    window[::2, 0, :, MOMENT_SUM] = -np.inf
    availability, intermittent = optical_integrity_metrics(window)
    assert availability < 100.0
    assert intermittent == 1


def test_eeg_synchronized_burst_flat_noise_and_contact_diagnostics():
    rng = np.random.default_rng(7)
    samples = 1500
    times = np.arange(samples) / 500.0
    eeg = np.full((samples, 32, 2), -np.inf, dtype=np.float32)
    for channel in range(8):
        noise_sigma = 20.0 if channel == 2 else 3.0
        eeg[:, channel, 0] = 8.0 * np.sin(2 * np.pi * 10.0 * times + channel) + rng.normal(
            0.0, noise_sigma, samples
        )
        eeg[:, channel, 1] = 0.2 if channel == 3 else 0.8
    eeg[:, 1, 0] = 0.0
    artifact = np.exp(-0.5 * ((times - 2.65) / 0.04) ** 2)
    burst = 150.0 * artifact * np.sin(2 * np.pi * 31.0 * times)
    for channel in (0, 3, 4, 5, 6, 7):
        eeg[:, channel, 0] += burst

    intensity, burden, flat, noisy, low_contact = eeg_artifact_metrics(eeg)
    assert intensity > 60.0
    assert burden > 0.0
    assert flat == 1
    assert noisy == 1
    assert low_contact == 1

    optical = optical_window()
    report = build_quality_report(optical, eeg)
    titles = {alert["title"] for alert in report.alerts}
    assert "EEG artifact burst" in titles
    assert "Flat EEG channels" in titles
    assert "Noisy EEG channels" in titles
    assert "Low EEG contact" in titles


def test_synthetic_stream_contains_detectable_deterministic_artifact_episode():
    stream = SyntheticKernelStream(realtime=False)
    chunks = []
    eeg_chunks = []
    while sum(len(chunk.optical_timestamps) for chunk in chunks) < 53:
        chunk = stream.read()
        chunks.append(chunk)
        eeg_chunks.append(chunk)
    optical = np.concatenate([chunk.moments for chunk in chunks], axis=0)
    eeg = np.concatenate([chunk.eeg for chunk in eeg_chunks], axis=0)
    report = build_quality_report(optical, eeg)
    assert report.optical_motion_intensity > 60.0
    assert report.optical_motion_burden > 0.0
    assert report.eeg_artifact_intensity > 50.0
    assert report.eeg_artifact_burden > 0.0
    assert report.optical_intermittent_channels > 0
