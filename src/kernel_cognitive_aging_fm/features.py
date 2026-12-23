"""Moment-resolved block-response extraction from TD-fNIRS signals.

The signals are minimally processed, so extraction applies only transparent, reversible steps:

1. log-transform of the `sum` moment (photon counts), which makes its modulations approximately
   proportional to optical-density changes;
2. z-scoring per channel, wavelength and moment within each recording, which removes instrument
   and headset offsets while preserving the shape of condition contrasts;
3. block-averaging after a skip period, a simple model-free estimate of the steady-state response.

No filtering, motion correction or hemoglobin conversion is applied, matching the leakage-first
philosophy of the benchmark: fancy preprocessing is a hypothesis to test, not a default.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

MOMENTS = ("sum", "mean", "variance")


def preprocess_moments(data: np.ndarray, eps: float = 1e-9) -> np.ndarray:
    """Log-transform `sum` and z-score each channel/wavelength/moment over time.

    Parameters
    ----------
    data
        Array of shape (time, channel, wavelength, moment), with moment order
        (sum, mean, variance). NaNs are preserved and ignored in the statistics.
    """
    out = data.astype(np.float64, copy=True)
    intensity = out[:, :, :, 0]
    out[:, :, :, 0] = np.log(np.maximum(intensity, eps))
    mean = np.nanmean(out, axis=0, keepdims=True)
    std = np.nanstd(out, axis=0, keepdims=True)
    std = np.where(std < eps, np.nan, std)
    return (out - mean) / std


def block_responses(
    data: np.ndarray,
    time: np.ndarray,
    events: pd.DataFrame,
    conditions: list[str],
    skip: float = 5.0,
) -> dict[str, np.ndarray]:
    """Average z-scored signals within blocks of each condition.

    `skip` seconds at the start of each block are left out to allow for the hemodynamic delay.
    Returns one (channel, wavelength, moment) array per condition; conditions without any usable
    sample are all-NaN.
    """
    out: dict[str, np.ndarray] = {}
    for condition in conditions:
        mask = np.zeros(len(time), dtype=bool)
        rows = events[events["trial_type"] == condition]
        for _, event in rows.iterrows():
            start = float(event["onset"]) + skip
            stop = float(event["onset"]) + float(event["duration"])
            mask |= (time >= start) & (time < stop)
        if mask.any():
            out[condition] = np.nanmean(data[mask], axis=0)
        else:
            out[condition] = np.full(data.shape[1:], np.nan)
    return out


def contrast_topography(
    responses: dict[str, np.ndarray], condition_a: str, condition_b: str
) -> np.ndarray:
    """Condition difference (a - b), shape (channel, wavelength, moment)."""
    return responses[condition_a] - responses[condition_b]


def flatten_per_moment(topography: np.ndarray) -> dict[str, np.ndarray]:
    """Flatten (channel, wavelength, moment) into one vector per moment."""
    return {
        moment: topography[:, :, index].reshape(-1)
        for index, moment in enumerate(MOMENTS[: topography.shape[-1]])
    }


def correlation_per_moment(
    topo_a: np.ndarray, topo_b: np.ndarray, min_channels: int = 50
) -> dict[str, float]:
    """Pearson correlation between two topographies, separately per moment.

    Only channel/wavelength pairs finite in both topographies are used. Moments with fewer
    than `min_channels` shared finite entries are reported as NaN.
    """
    result: dict[str, float] = {}
    for moment, vec_a in flatten_per_moment(topo_a).items():
        vec_b = flatten_per_moment(topo_b)[moment]
        valid = np.isfinite(vec_a) & np.isfinite(vec_b)
        if valid.sum() < min_channels:
            result[moment] = float("nan")
            continue
        a = vec_a[valid] - vec_a[valid].mean()
        b = vec_b[valid] - vec_b[valid].mean()
        denom = float(np.sqrt((a**2).sum() * (b**2).sum()))
        result[moment] = float((a * b).sum() / denom) if denom > 0 else float("nan")
    return result
