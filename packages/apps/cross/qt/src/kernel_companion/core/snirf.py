"""SNIRF writing for Kernel TD-fNIRS moment exports.

The writer targets SNIRF moment time-domain measurements (``dataType`` 301).
Kernel's native moment units are picoseconds and picoseconds squared, while
SNIRF recommends unscaled SI units. Mean time is therefore converted to seconds
and variance to seconds squared before writing. Photon counts remain unitless.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime
from pathlib import Path

import h5py
import numpy as np

from kernel_companion.core.model import OpticalChannel, TelemetryEvent

MOMENT_ORDERS = np.asarray([0, 1, 2], dtype=np.float64)
# Kernel order: photon counts, mean time in picoseconds, variance in ps².
MOMENT_TO_SI_SCALES = np.asarray([1.0, 1e-12, 1e-24], dtype=np.float64)
MOMENT_UNITS = ("1", "s", "s2")
MOMENT_DATATYPE = 301


def _string_dtype():
    return h5py.string_dtype(encoding="utf-8", length=None)


def _write_string(group: h5py.Group, name: str, value: str) -> None:
    group.create_dataset(name, data=value, dtype=_string_dtype())


def _write_string_array(
    group: h5py.Group, name: str, values: list[str], column: bool = True
) -> None:
    array = np.asarray(values, dtype=object)
    if column:
        array = array.reshape((-1, 1))
    group.create_dataset(name, data=array, dtype=_string_dtype())


def _fallback_position(kind: str, module: int, optode: int) -> tuple[float, float, float]:
    """Construct deterministic nominal probe-space coordinates when geometry is absent."""
    row, col = divmod(max(module, 0), 8)
    base_x = col * 42.0
    base_y = row * 42.0
    angle = (optode % 6) * math.pi / 3.0
    offset = 5.0 if kind == "source" else 12.0
    return (
        base_x + offset * math.cos(angle),
        base_y + offset * math.sin(angle),
        0.0,
    )


def _optodes(
    channels: list[OpticalChannel],
) -> tuple[dict, dict, np.ndarray, np.ndarray, list, list]:
    sources: dict[tuple[int, int], int] = {}
    detectors: dict[tuple[int, int], int] = {}
    for channel in channels:
        source_key = (channel.source_module, channel.source_id)
        detector_key = (channel.detector_module, channel.detector_id)
        sources.setdefault(source_key, len(sources))
        detectors.setdefault(detector_key, len(detectors))

    source_positions = np.zeros((len(sources), 3), dtype=np.float64)
    detector_positions = np.zeros((len(detectors), 3), dtype=np.float64)
    source_labels: list[str | None] = [None] * len(sources)
    detector_labels: list[str | None] = [None] * len(detectors)

    for channel in channels:
        source_key = (channel.source_module, channel.source_id)
        detector_key = (channel.detector_module, channel.detector_id)
        source_index = sources[source_key]
        detector_index = detectors[detector_key]
        if source_labels[source_index] is None:
            source_labels[source_index] = f"S{channel.source_module + 1}_{channel.source_id + 1}"
            position = channel.source_position or _fallback_position(
                "source", channel.source_module, channel.source_id
            )
            source_positions[source_index] = np.asarray(position, dtype=np.float64)[:3]
        if detector_labels[detector_index] is None:
            detector_labels[detector_index] = (
                f"D{channel.detector_module + 1}_{channel.detector_id + 1}"
            )
            position = channel.detector_position or _fallback_position(
                "detector", channel.detector_module, channel.detector_id
            )
            detector_positions[detector_index] = np.asarray(position, dtype=np.float64)[:3]

    return (
        sources,
        detectors,
        source_positions,
        detector_positions,
        source_labels,
        detector_labels,
    )


def _measurement_series(
    moments: np.ndarray,
    channels: list[OpticalChannel],
    wavelengths_nm: list[float],
) -> tuple[np.ndarray, list[tuple[OpticalChannel, int, int]]]:
    """Flatten moments as sample × measurement, converting moment units to SI."""
    if moments.size == 0:
        return np.empty((0, 0), dtype=np.float32), []
    wavelength_count = min(len(wavelengths_nm), moments.shape[2])
    moment_count = min(3, moments.shape[3])
    entries: list[tuple[OpticalChannel, int, int]] = []
    columns: list[np.ndarray] = []
    for channel_index, channel in enumerate(channels[: moments.shape[1]]):
        for wavelength_index in range(wavelength_count):
            for moment_index in range(moment_count):
                values = moments[:, channel_index, wavelength_index, moment_index].astype(
                    np.float32
                )
                values = values * np.float32(MOMENT_TO_SI_SCALES[moment_index])
                columns.append(values)
                entries.append((channel, wavelength_index, moment_index))
    if not columns:
        return np.empty((len(moments), 0), dtype=np.float32), []
    return np.stack(columns, axis=1).astype(np.float32), entries


def write_snirf(
    path: str | Path,
    optical_timestamps: np.ndarray,
    moments: np.ndarray,
    channels: list[OpticalChannel],
    events: list[TelemetryEvent] | tuple[TelemetryEvent, ...] = (),
    metadata: dict | None = None,
    eeg_timestamps: np.ndarray | None = None,
    eeg: np.ndarray | None = None,
) -> Path:
    """Write a standards-oriented SNIRF HDF5 file.

    Positions are probe-space sensor coordinates, not anatomical coordinates.
    If hardware geometry is unavailable, deterministic nominal coordinates are
    used so required optode position fields remain present; this is identified
    in metadata.
    """
    path = Path(path)
    metadata = dict(metadata or {})
    wavelengths = metadata.get("wavelengths_nm") or [690.0, 905.0]
    wavelengths = [float(value) for value in wavelengths][:2]
    if len(wavelengths) < 2:
        wavelengths = (wavelengths + [690.0, 905.0])[:2]

    optical_timestamps = np.asarray(optical_timestamps, dtype=np.float64)
    moments = np.asarray(moments, dtype=np.float32)
    if moments.ndim != 4 or len(optical_timestamps) == 0 or moments.shape[0] == 0:
        raise ValueError("SNIRF export requires non-empty optical moment data")
    time = optical_timestamps - optical_timestamps[0]
    series, entries = _measurement_series(moments, channels, wavelengths)
    if series.shape[1] == 0:
        raise ValueError("SNIRF export requires at least one optical measurement")
    sources, detectors, source_positions, detector_positions, source_labels, detector_labels = (
        _optodes(channels)
    )

    start = datetime.fromtimestamp(metadata.get("started_unix", optical_timestamps[0]), UTC)
    with h5py.File(path, "w") as handle:
        _write_string(handle, "formatVersion", "1.1")
        nirs = handle.create_group("nirs")
        meta = nirs.create_group("metaDataTags")
        required = {
            "SubjectID": str(metadata.get("subject_id") or "unknown"),
            "MeasurementDate": start.strftime("%Y-%m-%d"),
            "MeasurementTime": start.strftime("%H:%M:%S.%f")[:-4] + "Z",
            "LengthUnit": "mm",
            "TimeUnit": "s",
            "FrequencyUnit": "Hz",
        }
        for key, value in required.items():
            _write_string(meta, key, value)
        optional_text = {
            "Creator": "Kernel Companion",
            "Operator": metadata.get("operator_name", ""),
            "SessionLabel": metadata.get("session_label", ""),
            "SessionNotes": metadata.get("session_notes", ""),
            "CoordinateSystemDescription": (
                "Probe-space sensor coordinates in millimetres; not anatomical "
                "or cortical source coordinates."
            ),
            "NominalGeometryNote": (
                "Missing hardware endpoint positions are represented by deterministic "
                "nominal probe-space coordinates."
            ),
            "KernelMomentInputUnits": (
                "Input moments are counts, mean time in picoseconds, and variance in "
                "picoseconds squared; moments 1 and 2 are converted to seconds and "
                "seconds squared for SNIRF."
            ),
        }
        for key, value in optional_text.items():
            if value:
                _write_string(meta, key, str(value))
        meta.create_dataset(
            "OpticalSampleRateHz",
            data=float(
                metadata.get("optical_rate_hz", metadata.get("estimated_optical_rate_hz", 0.0))
            ),
        )
        meta.create_dataset(
            "EegSampleRateHz",
            data=float(metadata.get("eeg_rate_hz", metadata.get("estimated_eeg_rate_hz", 0.0))),
        )

        probe = nirs.create_group("probe")
        probe.create_dataset("wavelengths", data=np.asarray(wavelengths, dtype=np.float64))
        probe.create_dataset("momentOrders", data=MOMENT_ORDERS)
        probe.create_dataset("sourcePos3D", data=source_positions)
        probe.create_dataset("detectorPos3D", data=detector_positions)
        probe.create_dataset("sourcePos2D", data=source_positions[:, :2])
        probe.create_dataset("detectorPos2D", data=detector_positions[:, :2])
        _write_string_array(probe, "sourceLabels", [str(v) for v in source_labels])
        _write_string_array(
            probe, "detectorLabels", [str(v) for v in detector_labels], column=False
        )
        _write_string(
            probe,
            "coordinateSystemDescription",
            "Sensor/probe coordinates in millimetres; no cortical localization is implied.",
        )

        data_group = nirs.create_group("data1")
        data_group.create_dataset("dataTimeSeries", data=series, compression="gzip")
        data_group.create_dataset("time", data=time)
        for measurement_index, (channel, wavelength_index, moment_index) in enumerate(entries, 1):
            measurement = data_group.create_group(f"measurementList{measurement_index}")
            measurement.create_dataset("dataType", data=np.int32(MOMENT_DATATYPE))
            measurement.create_dataset(
                "sourceIndex",
                data=np.int32(sources[(channel.source_module, channel.source_id)] + 1),
            )
            measurement.create_dataset(
                "detectorIndex",
                data=np.int32(detectors[(channel.detector_module, channel.detector_id)] + 1),
            )
            measurement.create_dataset("wavelengthIndex", data=np.int32(wavelength_index + 1))
            measurement.create_dataset("dataTypeIndex", data=np.int32(moment_index + 1))
            measurement.create_dataset(
                "sourceModuleIndex", data=np.int32(channel.source_module + 1)
            )
            measurement.create_dataset(
                "detectorModuleIndex", data=np.int32(channel.detector_module + 1)
            )
            _write_string(measurement, "dataUnit", MOMENT_UNITS[moment_index])

        grouped_events: dict[str, list[float]] = {}
        origin = optical_timestamps[0]
        for event in events:
            # Group by the semantic condition label when one exists. Kernel task
            # events often share the stream name while their values distinguish
            # conditions such as go/stop; collapsing them would lose meaning.
            label = (event.value or event.name).strip() or "event"
            if event.session_time is not None:
                onset = float(event.session_time)
            else:
                onset = float(event.timestamp) - float(origin)
            grouped_events.setdefault(label, []).append(onset)
        for stim_index, (label, onsets) in enumerate(sorted(grouped_events.items()), 1):
            stim = nirs.create_group(f"stim{stim_index}")
            _write_string(stim, "name", label)
            rows = np.asarray([[onset, 0.0, 1.0] for onset in sorted(onsets)], dtype=np.float64)
            stim.create_dataset("data", data=rows)

        if eeg_timestamps is not None and eeg is not None:
            eeg_timestamps = np.asarray(eeg_timestamps, dtype=np.float64)
            eeg = np.asarray(eeg, dtype=np.float32)
            if len(eeg_timestamps) and eeg.ndim == 3:
                eeg_time = eeg_timestamps - optical_timestamps[0]
                aux_index = 1
                for channel_index in range(eeg.shape[1]):
                    for data_type, suffix, unit in (
                        (0, "voltage", "V"),
                        (1, "contact_quality", "1"),
                    ):
                        aux = nirs.create_group(f"aux{aux_index}")
                        aux_index += 1
                        _write_string(aux, "name", f"eeg_{channel_index + 1}_{suffix}")
                        values = (
                            eeg[:, channel_index, data_type].astype(np.float32).reshape((-1, 1))
                        )
                        if data_type == 0:
                            values = values * np.float32(1e-6)  # microvolts to volts
                        aux.create_dataset("dataTimeSeries", data=values, compression="gzip")
                        aux.create_dataset("time", data=eeg_time)
                        aux.create_dataset("timeOffset", data=np.asarray([0.0], dtype=np.float64))
                        _write_string(aux, "dataUnit", unit)

    return path


def validate_snirf_structure(path: str | Path) -> dict[str, int | bool]:
    """Perform a lightweight structural validation of a written SNIRF file."""
    path = Path(path)
    with h5py.File(path, "r") as handle:
        required = [
            "formatVersion",
            "nirs/metaDataTags/SubjectID",
            "nirs/metaDataTags/MeasurementDate",
            "nirs/metaDataTags/MeasurementTime",
            "nirs/metaDataTags/LengthUnit",
            "nirs/metaDataTags/TimeUnit",
            "nirs/metaDataTags/FrequencyUnit",
            "nirs/probe/wavelengths",
            "nirs/probe/momentOrders",
            "nirs/probe/sourcePos3D",
            "nirs/probe/detectorPos3D",
            "nirs/data1/dataTimeSeries",
            "nirs/data1/time",
        ]
        missing = [item for item in required if item not in handle]
        if missing:
            raise ValueError(f"SNIRF file is missing required fields: {', '.join(missing)}")
        data_group = handle["nirs/data1"]
        measurement_count = sum(1 for key in data_group if key.startswith("measurementList"))
        series_columns = int(data_group["dataTimeSeries"].shape[1])
        if measurement_count != series_columns:
            raise ValueError("SNIRF measurement list count does not match dataTimeSeries columns")
        nirs = handle["nirs"]
        stim_count = sum(1 for key in nirs if key.startswith("stim"))
        aux_count = sum(1 for key in nirs if key.startswith("aux"))
        return {
            "valid": True,
            "measurements": measurement_count,
            "samples": int(data_group["dataTimeSeries"].shape[0]),
            "stimuli": stim_count,
            "auxiliary": aux_count,
        }
