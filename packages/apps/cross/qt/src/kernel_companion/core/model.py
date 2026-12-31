"""Shared telemetry data model.

Kernel streams are not sample-aligned across modalities: optical moments arrive at
whole-head fNIRS rate, EEG at a faster electrical rate, and retained-channel quality
at its own cadence. The chunk model therefore keeps separate timestamp arrays.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class OpticalChannel:
    """One source-detector channel in the flattened optical array.

    Endpoint positions are optional millimetre-scale probe coordinates. They
    describe sensor geometry only and are not anatomical source locations.
    """

    key: str
    source_module: int
    source_id: int
    detector_module: int
    detector_id: int
    separation_mm: float
    source_position: tuple[float, float, float] | None = None
    detector_position: tuple[float, float, float] | None = None


@dataclass(frozen=True)
class TelemetryEvent:
    """A portable event with both wall-clock and active-session timing.

    `timestamp` is UNIX epoch seconds when the companion observed the event.
    `session_time` is seconds of active acquisition time, excluding pauses, and
    is filled by the session controller when events enter GUI-owned storage.
    `stream_timestamp` preserves the original device/stream timestamp when one
    exists; its clock is device-defined and is not assumed to be UNIX time.
    """

    timestamp: float
    name: str
    value: str = ""
    source: str = "local"
    session_time: float | None = None
    stream_timestamp: float | None = None


def empty_moments(channels: int = 0) -> np.ndarray:
    return np.empty((0, channels, 2, 3), dtype=np.float32)


@dataclass
class TelemetryChunk:
    optical_timestamps: np.ndarray = field(default_factory=lambda: np.empty(0, dtype=np.float64))
    moments: np.ndarray = field(default_factory=empty_moments)
    eeg_timestamps: np.ndarray = field(default_factory=lambda: np.empty(0, dtype=np.float64))
    eeg: np.ndarray = field(default_factory=lambda: np.empty((0, 32, 2), dtype=np.float32))
    retained_timestamps: np.ndarray = field(default_factory=lambda: np.empty(0, dtype=np.float64))
    retained: np.ndarray = field(default_factory=lambda: np.empty((0, 48), dtype=np.float32))
    events: tuple[TelemetryEvent, ...] = ()

    @property
    def has_data(self) -> bool:
        return (
            len(self.optical_timestamps) > 0
            or len(self.eeg_timestamps) > 0
            or len(self.retained_timestamps) > 0
            or bool(self.events)
        )


def concatenate_chunks(chunks: list[TelemetryChunk], channels: int) -> TelemetryChunk:
    """Concatenate pending chunks while tolerating modalities absent from some chunks."""
    chunks = [chunk for chunk in chunks if chunk.has_data]
    if not chunks:
        return TelemetryChunk(moments=empty_moments(channels))

    def cat_time(field: str) -> np.ndarray:
        arrays = [getattr(chunk, field) for chunk in chunks if len(getattr(chunk, field))]
        return np.concatenate(arrays) if arrays else np.empty(0, dtype=np.float64)

    optical_arrays = [chunk.moments for chunk in chunks if len(chunk.optical_timestamps)]
    eeg_arrays = [chunk.eeg for chunk in chunks if len(chunk.eeg_timestamps)]
    retained_arrays = [chunk.retained for chunk in chunks if len(chunk.retained_timestamps)]
    events = tuple(event for chunk in chunks for event in chunk.events)
    return TelemetryChunk(
        optical_timestamps=cat_time("optical_timestamps"),
        moments=(
            np.concatenate(optical_arrays, axis=0) if optical_arrays else empty_moments(channels)
        ),
        eeg_timestamps=cat_time("eeg_timestamps"),
        eeg=(
            np.concatenate(eeg_arrays, axis=0)
            if eeg_arrays
            else np.empty((0, 32, 2), dtype=np.float32)
        ),
        retained_timestamps=cat_time("retained_timestamps"),
        retained=(
            np.concatenate(retained_arrays, axis=0)
            if retained_arrays
            else np.empty((0, 48), dtype=np.float32)
        ),
        events=events,
    )
