"""Per-channel optical inventory, filtering, selection, and trace summaries."""

from __future__ import annotations

import numpy as np

from kernel_companion.core.metrics import delta_optical_density, finite_positive
from kernel_companion.core.model import OpticalChannel
from kernel_companion.core.stream import MOMENT_MEAN, MOMENT_SUM, MOMENT_VARIANCE


def _availability(window: np.ndarray) -> np.ndarray:
    if len(window) == 0 or window.ndim != 4 or window.shape[1] == 0:
        return np.zeros(0, dtype=np.float32)
    counts = window[:, :, :, MOMENT_SUM]
    return finite_positive(counts).any(axis=2).mean(axis=0) * 100.0


def build_channel_inventory(
    window: np.ndarray, channels: list[OpticalChannel]
) -> list[dict[str, object]]:
    """Build deterministic channel rows with transparent availability states."""
    availability = _availability(window)
    rows: list[dict[str, object]] = []
    for index, channel in enumerate(channels):
        fraction = float(availability[index]) if index < len(availability) else 0.0
        intermittent = 20.0 <= fraction < 95.0
        valid = fraction >= 95.0
        invalid = fraction < 20.0
        positioned = channel.source_position is not None and channel.detector_position is not None
        separation_class = "long" if channel.separation_mm >= 20.0 else "short"
        if valid:
            state = "valid"
        elif intermittent:
            state = "intermittent"
        else:
            state = "invalid" if invalid or len(window) else "pending"
        rows.append(
            {
                "index": index,
                "key": channel.key,
                "module": channel.source_module,
                "sourceModule": channel.source_module,
                "detectorModule": channel.detector_module,
                "source": channel.source_id,
                "detector": channel.detector_id,
                "identity": (
                    f"M{channel.source_module:02d}·S{channel.source_id} → "
                    f"M{channel.detector_module:02d}·D{channel.detector_id}"
                ),
                "separation": float(channel.separation_mm),
                "separationText": f"{channel.separation_mm:.1f} mm",
                "separationClass": separation_class,
                "positioned": positioned,
                "geometryText": "probe-space" if positioned else "nominal/missing",
                "valid": valid,
                "availability": fraction,
                "availabilityText": f"{fraction:.0f}%",
                "intermittent": intermittent,
                "state": state,
                "searchText": (
                    f"{channel.key} m{channel.source_module} m{channel.detector_module} "
                    f"s{channel.source_id} d{channel.detector_id} {separation_class} {state}"
                ).lower(),
            }
        )
    return rows


def filter_channel_inventory(
    rows: list[dict[str, object]],
    query: str = "",
    module: int = -1,
    separation_class: str = "all",
    state: str = "all",
    limit: int = 160,
) -> list[dict[str, object]]:
    """Filter rows deterministically and bound the model exposed to QML."""
    tokens = query.lower().split()
    result: list[dict[str, object]] = []
    for row in rows:
        if tokens and not all(token in str(row["searchText"]) for token in tokens):
            continue
        if module >= 0 and module not in (int(row["sourceModule"]), int(row["detectorModule"])):
            continue
        if separation_class in {"long", "short"} and row["separationClass"] != separation_class:
            continue
        if state in {"valid", "intermittent", "invalid", "pending"} and row["state"] != state:
            continue
        if state == "positioned" and not row["positioned"]:
            continue
        if state == "unpositioned" and row["positioned"]:
            continue
        result.append(row)
        if len(result) >= max(1, limit):
            break
    return result


def _finite_median(values: np.ndarray, default: float = 0.0) -> float:
    finite = np.asarray(values)[np.isfinite(values)]
    if not len(finite):
        return default
    return float(np.median(finite))


def _display_trace(values: np.ndarray) -> list[float]:
    arr = np.asarray(values, dtype=np.float32)
    finite = np.isfinite(arr)
    if finite.sum() < 2:
        return [50.0] * len(arr)
    center = float(np.nanmedian(arr))
    scale = float(np.nanpercentile(np.abs(arr - center), 90))
    if not np.isfinite(scale) or scale < 1e-9:
        normalized = np.zeros_like(arr, dtype=np.float32)
    else:
        normalized = np.clip((arr - center) / (2.5 * scale), -1.0, 1.0)
    normalized[~finite] = 0.0
    return [float(value) for value in (50.0 + normalized * 45.0)]


def channel_detail(
    window: np.ndarray,
    channels: list[OpticalChannel],
    index: int,
    maximum_samples: int = 180,
) -> dict[str, object]:
    """Return selected-channel identity, quality, moments, and display traces."""
    if not 0 <= index < len(channels):
        raise IndexError(f"optical channel index {index} is outside 0…{len(channels) - 1}")
    inventory = build_channel_inventory(window, channels)[index]
    detail: dict[str, object] = dict(inventory)
    detail.update(
        {
            "redSeries": [],
            "infraredSeries": [],
            "redCount": 0.0,
            "infraredCount": 0.0,
            "redMeanTime": 0.0,
            "infraredMeanTime": 0.0,
            "redMeanShift": 0.0,
            "infraredMeanShift": 0.0,
            "redVarianceShift": 0.0,
            "infraredVarianceShift": 0.0,
        }
    )
    if len(window) == 0 or window.ndim != 4 or index >= window.shape[1]:
        return detail

    selected = window[-max(1, min(maximum_samples, len(window))) :, index, :, :]
    delta = delta_optical_density(selected[:, None, :, :])[:, 0, :]
    detail["redSeries"] = _display_trace(delta[:, 0])
    detail["infraredSeries"] = _display_trace(delta[:, 1])

    for wavelength, prefix in ((0, "red"), (1, "infrared")):
        counts = selected[:, wavelength, MOMENT_SUM]
        mean_time = selected[:, wavelength, MOMENT_MEAN]
        variance = selected[:, wavelength, MOMENT_VARIANCE]
        recent_count = counts[-max(1, min(8, len(counts))) :]
        detail[f"{prefix}Count"] = _finite_median(recent_count)
        detail[f"{prefix}MeanTime"] = _finite_median(mean_time)
        first = max(1, len(mean_time) // 4)
        baseline_mean = _finite_median(mean_time[:first])
        recent_mean = _finite_median(mean_time[-max(1, min(8, len(mean_time))) :])
        detail[f"{prefix}MeanShift"] = recent_mean - baseline_mean
        baseline_variance = _finite_median(variance[:first])
        recent_variance = _finite_median(variance[-max(1, min(8, len(variance))) :])
        detail[f"{prefix}VarianceShift"] = (
            (recent_variance - baseline_variance) / max(abs(baseline_variance), 1.0) * 100.0
        )

    detail["summaryText"] = (
        f"{detail['availabilityText']} available · {detail['separationClass']} "
        f"{detail['separationText']} · {detail['geometryText']}"
    )
    return detail
