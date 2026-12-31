"""Signal quality and transparent real-time summaries for Kernel telemetry."""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
from scipy.signal import welch

from kernel_companion.core.model import OpticalChannel
from kernel_companion.core.stream import MOMENT_MEAN, MOMENT_SUM, MOMENT_VARIANCE


@dataclass(frozen=True)
class OpticalSummary:
    optical_quality: float
    coupling: float
    active_modules: int
    valid_channels: int
    long_response: float
    scalp_response: float
    mean_time_shift: float
    variance_shift: float
    long_channels: int
    short_channels: int


def finite_positive(values: np.ndarray) -> np.ndarray:
    return np.isfinite(values) & (values > 0)


def _baseline(values: np.ndarray, samples: int = 24) -> np.ndarray:
    valid = finite_positive(values)
    # Use the early portion of the trailing window as reference. When fewer
    # than ``samples`` points exist, do not contaminate the reference with the
    # most recent response being measured.
    first = min(samples, max(1, values.shape[0] // 4))
    base = values[:first].copy()
    base[~valid[:first]] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        with np.errstate(invalid="ignore"):
            return np.nanmean(base, axis=0)


def delta_optical_density(window: np.ndarray) -> np.ndarray:
    """Compute `-log10(N/N0)` for zeroth moments in a `(t,ch,w,m)` window."""
    counts = window[:, :, :, MOMENT_SUM].astype(np.float32)
    valid = finite_positive(counts)
    safe = np.where(valid, counts, np.nan)
    baseline = _baseline(counts)
    with np.errstate(invalid="ignore", divide="ignore"):
        delta = -np.log10(safe / baseline[None, :, :])
    delta[~np.isfinite(delta)] = np.nan
    return delta


def channel_validity(window: np.ndarray) -> np.ndarray:
    counts = window[:, :, :, MOMENT_SUM]
    return finite_positive(counts).any(axis=(0, 2))


def summarize_optics(
    window: np.ndarray,
    channels: list[OpticalChannel],
    retained: np.ndarray | None = None,
) -> OpticalSummary:
    """Return conservative quality and moment-response summaries.

    Responses are scaled display heuristics, not physiological concentration
    estimates. Long/short labels come only from source-detector separation.
    """
    if len(window) == 0 or not channels:
        return OpticalSummary(0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    validity = channel_validity(window)
    valid_count = int(validity.sum())
    separations = np.array([channel.separation_mm for channel in channels])
    long_mask = validity & (separations >= 20.0)
    short_mask = validity & (separations < 20.0)

    delta = delta_optical_density(window)
    recent = delta[-max(4, min(24, len(delta))) :]

    def response(mask: np.ndarray) -> float:
        if not mask.any():
            return 0.0
        values = np.abs(recent[:, mask, :])
        with np.errstate(invalid="ignore"):
            mean_delta = np.nanmean(values)
        if not np.isfinite(mean_delta):
            return 0.0
        # A 0.05 OD change is already large for display scaling. This is only a
        # normalized operator cue, not a physiological unit.
        return float(np.clip(mean_delta / 0.05 * 100.0, 0.0, 100.0))

    mean = window[:, :, :, MOMENT_MEAN].astype(np.float32)
    variance = window[:, :, :, MOMENT_VARIANCE].astype(np.float32)
    valid_mean = np.isfinite(mean)
    baseline_mean = np.nanmean(np.where(valid_mean[:24], mean[:24], np.nan), axis=0)
    latest_mean = np.nanmean(np.where(valid_mean[-8:], mean[-8:], np.nan), axis=0)
    mean_shift = latest_mean - baseline_mean
    variance_valid = np.isfinite(variance)
    baseline_var = np.nanmean(np.where(variance_valid[:24], variance[:24], np.nan), axis=0)
    latest_var = np.nanmean(np.where(variance_valid[-8:], variance[-8:], np.nan), axis=0)
    variance_shift = (latest_var - baseline_var) / np.maximum(np.abs(baseline_var), 1.0) * 100.0

    selected_mean = mean_shift[long_mask]
    selected_var = variance_shift[long_mask]
    mean_time_shift = (
        float(np.nanmedian(selected_mean)) if np.isfinite(selected_mean).any() else 0.0
    )
    variance_shift_value = (
        float(np.nanmedian(selected_var)) if np.isfinite(selected_var).any() else 0.0
    )

    optical_quality = float(valid_count / max(1, len(channels)) * 100.0)
    active_modules = 0
    coupling = 0.0
    if retained is not None and len(retained):
        latest = retained[-1]
        connected = latest >= 0.0
        active_modules = int((latest >= 0.25).sum())
        coupling = float(np.clip(np.nanmean(np.where(connected, latest, np.nan)) * 100.0, 0, 100))

    return OpticalSummary(
        optical_quality=optical_quality,
        coupling=coupling,
        active_modules=active_modules,
        valid_channels=valid_count,
        long_response=response(long_mask),
        scalp_response=response(short_mask),
        mean_time_shift=mean_time_shift,
        variance_shift=variance_shift_value,
        long_channels=int(long_mask.sum()),
        short_channels=int(short_mask.sum()),
    )


def eeg_quality(eeg_window: np.ndarray) -> float:
    if len(eeg_window) == 0:
        return 0.0
    impedance = eeg_window[-min(len(eeg_window), 64) :, :, 1]
    populated = np.isfinite(impedance)
    if not populated.any():
        return 0.0
    quality = np.where(populated, impedance, np.nan)
    return float(np.nanmean(quality) * 100.0)


def estimate_sampling_rate(timestamps: np.ndarray, default: float = 500.0) -> float:
    """Estimate a stream rate from timestamps without trusting wall-clock metadata."""
    arr = np.asarray(timestamps, dtype=float)
    if len(arr) < 3:
        return default
    diffs = np.diff(arr)
    diffs = diffs[np.isfinite(diffs) & (diffs > 0)]
    if not len(diffs):
        return default
    rate = 1.0 / float(np.median(diffs))
    return rate if 1.0 <= rate <= 5000.0 else default


def eeg_band_summary(
    eeg_window: np.ndarray, sampling_rate: float = 500.0
) -> list[dict[str, object]]:
    """Welch relative band powers over populated EEG channels."""
    if len(eeg_window) < int(sampling_rate):
        zero = {"name": "—", "value": 0.0}
        return [zero.copy() for _ in range(4)]
    voltage = eeg_window[:, :, 0]
    channel_mask = np.isfinite(voltage).sum(axis=0) > len(voltage) // 2
    if not channel_mask.any():
        return []
    signals = voltage[:, channel_mask].T
    freqs, psd = welch(signals, fs=sampling_rate, nperseg=min(len(signals[0]), 256), axis=1)
    bands = {"delta": (1, 4), "theta": (4, 8), "alpha": (8, 13), "beta": (13, 30)}
    total_mask = (freqs >= 1) & (freqs <= 30)
    # Integrate spectral density across frequency bins. Averaging density
    # instead would make narrow high-amplitude bands exceed 100% of the total.
    total = psd[:, total_mask].sum()
    rows = []
    for name, (lo, hi) in bands.items():
        mask = (freqs >= lo) & (freqs < hi)
        power = psd[:, mask].sum()
        rows.append({"name": name, "value": float(power / max(total, 1e-12) * 100.0)})
    return rows


def robust_normalize(values: np.ndarray) -> np.ndarray:
    arr = np.asarray(values, dtype=np.float32)
    finite = np.isfinite(arr)
    if finite.sum() < 4:
        return np.zeros_like(arr, dtype=np.float32)
    center = np.nanmedian(arr)
    scale = np.nanpercentile(np.abs(arr - center), 90)
    if not np.isfinite(scale) or scale < 1e-9:
        return np.zeros_like(arr, dtype=np.float32)
    return np.clip((arr - center) / (2.5 * scale), -1.0, 1.0)


def optical_display_series(
    window: np.ndarray, channels: list[OpticalChannel], maximum: int = 8
) -> list[list[float]]:
    """Return normalized red-wavelength ΔOD traces for diverse valid channels."""
    if len(window) < 4 or not channels:
        return []
    delta = delta_optical_density(window)[:, :, 0]
    validity = channel_validity(window)
    candidates = np.flatnonzero(validity)
    if not len(candidates):
        return []
    # Prefer long channels but retain one channel per module where possible.
    separations = np.array([channel.separation_mm for channel in channels])
    ordered = sorted(candidates, key=lambda i: separations[i], reverse=True)
    selected: list[int] = []
    used_modules: set[int] = set()
    for index in ordered:
        module = round((channels[index].source_module + channels[index].detector_module) / 2)
        if module in used_modules and len(selected) < maximum // 2:
            continue
        selected.append(int(index))
        used_modules.add(module)
        if len(selected) >= maximum:
            break
    series = []
    for index in selected:
        series.append([float(x) for x in robust_normalize(delta[:, index]).tolist()])
    return series


def eeg_display_series(eeg_window: np.ndarray, maximum: int = 8) -> list[list[float]]:
    if len(eeg_window) < 8:
        return []
    voltage = eeg_window[:, :, 0]
    valid = np.isfinite(voltage).sum(axis=0) > len(voltage) // 2
    selected = np.flatnonzero(valid)[:maximum]
    return [[float(x) for x in robust_normalize(voltage[:, ch]).tolist()] for ch in selected]


def module_quality_model(latest_retained: np.ndarray | None) -> list[dict[str, object]]:
    if latest_retained is None or not len(latest_retained):
        return []
    return [
        {
            "module": int(index),
            "quality": float(max(0.0, min(1.0, value))),
            "active": bool(value >= 0.0),
        }
        for index, value in enumerate(latest_retained)
        if value >= 0.0
    ]
