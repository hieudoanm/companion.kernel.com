"""Transparent real-time artifact and signal-integrity heuristics.

These diagnostics are operator quality cues. They identify suspicious measurement
periods and channel behavior; they do not remove artifacts or validate physiology.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from kernel_companion.core.metrics import delta_optical_density, finite_positive
from kernel_companion.core.stream import MOMENT_SUM


@dataclass(frozen=True)
class QualityReport:
    optical_motion_intensity: float
    optical_motion_burden: float
    optical_data_availability: float
    optical_intermittent_channels: int
    eeg_artifact_intensity: float
    eeg_artifact_burden: float
    eeg_flat_channels: int
    eeg_noisy_channels: int
    eeg_low_contact_channels: int
    alerts: tuple[dict[str, str], ...]


def optical_motion_metrics(
    window: np.ndarray, recent_samples: int = 48, intensity_samples: int = 8
) -> tuple[np.ndarray, float, float]:
    """Return normalized motion scores, current intensity, and recent burden.

    A global sudden change in zeroth-moment ΔOD is a practical motion cue. The
    threshold adapts to quiet data but is floored at 0.006 OD/sample so ordinary
    photon noise does not produce continuous alarms.
    """
    if len(window) < 3:
        return np.zeros(max(0, len(window)), dtype=np.float32), 0.0, 0.0
    delta = delta_optical_density(window)
    diffs = np.abs(np.diff(delta, axis=0)).reshape(len(delta) - 1, -1)
    enough_data = np.isfinite(diffs).sum(axis=1) >= max(4, diffs.shape[1] // 20)
    with np.errstate(invalid="ignore"):
        scores = np.nanmedian(np.where(enough_data[:, None], diffs, np.nan), axis=1)
    scores = np.where(np.isfinite(scores), scores, 0.0)
    center = float(np.median(scores)) if len(scores) else 0.0
    mad = float(np.median(np.abs(scores - center))) if len(scores) else 0.0
    threshold = max(0.006, center + 8.0 * 1.4826 * mad)
    flags = scores > threshold
    recent = flags[-max(1, min(recent_samples, len(flags))) :]
    burden = float(np.mean(recent) * 100.0) if len(recent) else 0.0
    normalized = np.clip(scores / max(threshold * 3.0, 1e-9) * 100.0, 0.0, 100.0)
    recent_scores = normalized[-max(1, min(intensity_samples, len(normalized))) :]
    intensity = float(np.max(recent_scores)) if len(recent_scores) else 0.0
    return np.concatenate([[0.0], normalized]).astype(np.float32), intensity, burden


def optical_integrity_metrics(window: np.ndarray) -> tuple[float, int]:
    """Return mean temporal data availability and intermittent-channel count."""
    if len(window) == 0 or window.ndim != 4 or window.shape[1] == 0:
        return 0.0, 0
    counts = window[:, :, :, MOMENT_SUM]
    valid_by_time = finite_positive(counts).any(axis=2)
    fractions = valid_by_time.mean(axis=0)
    availability = float(np.mean(fractions) * 100.0)
    intermittent = int(((fractions >= 0.2) & (fractions < 0.95)).sum())
    return availability, intermittent


def eeg_artifact_metrics(
    eeg_window: np.ndarray, recent_samples: int = 2500
) -> tuple[float, float, int, int, int]:
    """Return artifact intensity/burden plus flat, noisy, and low-contact counts."""
    if len(eeg_window) < 8 or eeg_window.ndim != 3 or eeg_window.shape[1] == 0:
        return 0.0, 0.0, 0, 0, 0
    voltage = eeg_window[:, :, 0].astype(np.float32)
    contact = eeg_window[:, :, 1].astype(np.float32)
    finite_fraction = np.isfinite(voltage).mean(axis=0)
    populated = finite_fraction > 0.5
    if not populated.any():
        return 0.0, 0.0, 0, 0, 0

    selected = voltage[:, populated]
    selected_contact = contact[:, populated]
    derivative = np.diff(selected, axis=0)
    center = np.nanmedian(derivative, axis=0)
    mad = np.nanmedian(np.abs(derivative - center[None, :]), axis=0)
    scale = np.maximum(1.4826 * mad, 0.5)
    z = np.abs((derivative - center[None, :]) / scale[None, :])
    z[~np.isfinite(z)] = 0.0
    channel_outliers = z > 5.0
    outlier_fraction = channel_outliers.mean(axis=1)
    artifact_flags = outlier_fraction >= 0.25
    recent = artifact_flags[-max(1, min(recent_samples, len(artifact_flags))) :]
    burden = float(np.mean(recent) * 100.0) if len(recent) else 0.0
    if len(outlier_fraction):
        recent_fraction = outlier_fraction[-max(1, min(recent_samples, len(outlier_fraction))) :]
        intensity = float(np.clip(np.max(recent_fraction) / 0.75 * 100.0, 0.0, 100.0))
    else:
        intensity = 0.0

    channel_std = np.nanstd(selected, axis=0)
    flat_channels = int((channel_std < 0.2).sum())
    noise_scale = np.nanstd(np.diff(selected, axis=0), axis=0)
    median_noise = float(np.nanmedian(noise_scale)) if len(noise_scale) else 0.0
    noisy_channels = int((noise_scale > max(8.0, median_noise * 1.8)).sum())
    latest_contact = selected_contact[-1]
    low_contact = int(np.sum(np.isfinite(latest_contact) & (latest_contact < 0.4)))
    return intensity, burden, flat_channels, noisy_channels, low_contact


def build_quality_report(optical_window: np.ndarray, eeg_window: np.ndarray) -> QualityReport:
    """Combine modality-specific diagnostics into conservative operator alerts."""
    _motion_series, optical_intensity, optical_burden = optical_motion_metrics(optical_window)
    availability, intermittent = optical_integrity_metrics(optical_window)
    eeg_intensity, eeg_burden, flat, noisy, low_contact = eeg_artifact_metrics(eeg_window)

    alerts: list[dict[str, str]] = []
    if optical_intensity >= 65.0 or optical_burden >= 25.0:
        alerts.append(
            {
                "severity": "critical",
                "title": "Optical motion artifact",
                "detail": "Sudden multichannel zeroth-moment change in the recent window",
            }
        )
    elif optical_burden >= 5.0:
        alerts.append(
            {
                "severity": "warning",
                "title": "Elevated optical motion",
                "detail": "Motion-like optical transients exceed the quiet-data baseline",
            }
        )
    if len(optical_window) and availability < 95.0:
        alerts.append(
            {
                "severity": "warning",
                "title": "Optical data dropouts",
                "detail": f"{availability:.1f}% temporal availability across optical channels",
            }
        )
    if eeg_intensity >= 45.0 or eeg_burden >= 10.0:
        alerts.append(
            {
                "severity": "critical",
                "title": "EEG artifact burst",
                "detail": "Large synchronized derivative outliers across populated EEG channels",
            }
        )
    elif eeg_intensity >= 25.0 or eeg_burden >= 1.0:
        alerts.append(
            {
                "severity": "warning",
                "title": "Elevated EEG artifacts",
                "detail": "Synchronized derivative outliers appear in a minority of recent samples",
            }
        )
    if flat:
        alerts.append(
            {
                "severity": "warning",
                "title": "Flat EEG channels",
                "detail": f"{flat} populated channel{'s' if flat != 1 else ''} show "
                "near-zero variance",
            }
        )
    if noisy:
        alerts.append(
            {
                "severity": "info",
                "title": "Noisy EEG channels",
                "detail": f"{noisy} channel{'s' if noisy != 1 else ''} exceed the array "
                "noise baseline",
            }
        )
    if low_contact:
        alerts.append(
            {
                "severity": "warning",
                "title": "Low EEG contact",
                "detail": f"{low_contact} channel{'s' if low_contact != 1 else ''} below 40% "
                "contact quality",
            }
        )
    if not alerts:
        alerts.append(
            {
                "severity": "ok",
                "title": "No active artifact alert",
                "detail": "Quality heuristics are within the current quiet-data baselines",
            }
        )

    return QualityReport(
        optical_motion_intensity=optical_intensity,
        optical_motion_burden=optical_burden,
        optical_data_availability=availability,
        optical_intermittent_channels=intermittent,
        eeg_artifact_intensity=eeg_intensity,
        eeg_artifact_burden=eeg_burden,
        eeg_flat_channels=flat,
        eeg_noisy_channels=noisy,
        eeg_low_contact_channels=low_contact,
        alerts=tuple(alerts),
    )
