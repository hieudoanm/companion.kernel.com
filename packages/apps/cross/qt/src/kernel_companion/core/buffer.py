"""Circular telemetry storage used by the real-time controller."""

from __future__ import annotations

import threading

import numpy as np

from kernel_companion.core.model import TelemetryChunk, TelemetryEvent


class CircularSeries:
    """Fixed-memory circular array with time in axis zero."""

    def __init__(self, capacity: int, shape: tuple[int, ...], dtype=np.float32) -> None:
        self.data = np.zeros((capacity, *shape), dtype=dtype)
        self.timestamps = np.zeros(capacity, dtype=np.float64)
        self.capacity = capacity
        self.write_index = 0
        self.count = 0

    def append(self, timestamps: np.ndarray, values: np.ndarray) -> None:
        if len(timestamps) == 0:
            return
        if values.shape[1:] != self.data.shape[1:]:
            raise ValueError(
                f"chunk shape {values.shape[1:]} does not match buffer {self.data.shape[1:]}"
            )
        for index in range(len(timestamps)):
            self.timestamps[self.write_index] = timestamps[index]
            self.data[self.write_index] = values[index]
            self.write_index = (self.write_index + 1) % self.capacity
            self.count = min(self.count + 1, self.capacity)

    def ordered(self, samples: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        if self.count == 0:
            return np.empty(0, dtype=np.float64), self.data[:0].copy()
        samples = min(samples or self.count, self.count)
        end = self.write_index
        start = (end - samples) % self.capacity
        if self.count < self.capacity or start < end:
            if start < end:
                return (
                    self.timestamps[start:end].copy(),
                    self.data[start:end].copy(),
                )
            # Count has not filled yet and write_index is zero.
            return self.timestamps[:samples].copy(), self.data[:samples].copy()
        ts = np.concatenate([self.timestamps[start:], self.timestamps[:end]])
        data = np.concatenate([self.data[start:], self.data[:end]], axis=0)
        return ts, data


class TelemetryBuffer:
    """Bounded optical, EEG, retained-quality and event storage."""

    def __init__(
        self,
        channels: int,
        optical_capacity: int = 720,
        eeg_capacity: int = 8192,
        retained_capacity: int = 720,
    ) -> None:
        self.channels = channels
        self.optical = CircularSeries(optical_capacity, (channels, 2, 3))
        self.eeg = CircularSeries(eeg_capacity, (32, 2))
        self.retained = CircularSeries(retained_capacity, (48,))
        self.events: list[TelemetryEvent] = []
        self._lock = threading.RLock()
        self.samples_written = 0
        self.eeg_samples_written = 0

    def append(self, chunk: TelemetryChunk) -> None:
        with self._lock:
            if len(chunk.optical_timestamps):
                self.optical.append(chunk.optical_timestamps, chunk.moments)
                self.samples_written += len(chunk.optical_timestamps)
            if len(chunk.eeg_timestamps):
                self.eeg.append(chunk.eeg_timestamps, chunk.eeg)
                self.eeg_samples_written += len(chunk.eeg_timestamps)
            if len(chunk.retained_timestamps):
                self.retained.append(chunk.retained_timestamps, chunk.retained)
            self.events.extend(chunk.events)

    def optical_window(self, samples: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        with self._lock:
            return self.optical.ordered(samples)

    def eeg_window(self, samples: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        with self._lock:
            return self.eeg.ordered(samples)

    def retained_window(self, samples: int | None = None) -> tuple[np.ndarray, np.ndarray]:
        with self._lock:
            return self.retained.ordered(samples)

    def add_event(self, event: TelemetryEvent) -> None:
        with self._lock:
            self.events.append(event)

    def events_snapshot(self) -> list[TelemetryEvent]:
        with self._lock:
            return list(self.events)

    def reset(self) -> None:
        self.__init__(
            self.channels,
            optical_capacity=self.optical.capacity,
            eeg_capacity=self.eeg.capacity,
            retained_capacity=self.retained.capacity,
        )
