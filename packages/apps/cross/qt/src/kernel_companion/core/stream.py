"""Kernel acquisition boundary: hardware telemetry plus a deterministic simulator."""

from __future__ import annotations

import queue
import threading
import time
from collections.abc import Iterable
from contextlib import suppress

import numpy as np

from kernel_companion.core.geometry import synthetic_module_positions
from kernel_companion.core.model import (
    OpticalChannel,
    TelemetryChunk,
    TelemetryEvent,
    concatenate_chunks,
)

MOMENT_SUM = 0
MOMENT_MEAN = 1
MOMENT_VARIANCE = 2
WAVELENGTH_RED = 0
WAVELENGTH_IR = 1


def canonical_index(
    source_module: int, source_id: int, detector_module: int, detector_id: int
) -> int:
    """Index in C-order after rearranging SDK moments to (sm, si, dm, di)."""
    return ((source_module * 3 + source_id) * 48 + detector_module) * 6 + detector_id


def _offset_position(
    center: tuple[float, float, float], x_offset: float, y_offset: float
) -> tuple[float, float, float]:
    return (center[0] + x_offset, center[1] + y_offset, center[2])


def _artifact_envelope(times: np.ndarray) -> np.ndarray:
    """Deterministic intermittent artifact envelope used only by the simulator."""
    phase = np.mod(np.asarray(times, dtype=float), 24.0)
    primary = np.exp(-0.5 * ((phase - 9.6) / 0.55) ** 2)
    secondary = 0.65 * np.exp(-0.5 * ((phase - 17.8) / 0.38) ** 2)
    return np.clip(primary + secondary, 0.0, 1.0)


def _synthetic_optode_positions(
    centers: dict[int, tuple[float, float, float]], module: int, source_id: int, detector_id: int
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    center = centers[module]
    source = _offset_position(center, source_id * 1.5, 0.0)
    angle = 2.0 * np.pi * detector_id / 6.0
    detector = _offset_position(center, float(np.cos(angle)) * 10.0, float(np.sin(angle)) * 10.0)
    return source, detector


def synthetic_channels(modules: int = 24) -> list[OpticalChannel]:
    """Procedural channel layout used only by the simulator.

    It includes short within-module channels and a smaller set of nominal long
    cross-module channels so downstream logic exercises the same separation-aware
    branches as real Kernel data. Positions are deterministic probe-space
    coordinates for visualization tests, not anatomical locations.
    """
    channels: list[OpticalChannel] = []
    centers = synthetic_module_positions(modules)
    for module in range(modules):
        for detector in range(6):
            source_position, detector_position = _synthetic_optode_positions(
                centers, module, 0, detector
            )
            channels.append(
                OpticalChannel(
                    key=f"M{module:02d}/S0-D{detector}/short",
                    source_module=module,
                    source_id=0,
                    detector_module=module,
                    detector_id=detector,
                    separation_mm=10.0,
                    source_position=source_position,
                    detector_position=detector_position,
                )
            )
    for module in range(modules - 1):
        for detector in (1, 4):
            separation = 28.0 + (module % 4) * 5.0
            source_position, _within_detector = _synthetic_optode_positions(
                centers, module, 1, detector
            )
            _cross_source, detector_position = _synthetic_optode_positions(
                centers, module + 1, 1, detector
            )
            channels.append(
                OpticalChannel(
                    key=f"M{module:02d}S1-M{module + 1:02d}D{detector}/long",
                    source_module=module,
                    source_id=1,
                    detector_module=module + 1,
                    detector_id=detector,
                    separation_mm=separation,
                    source_position=source_position,
                    detector_position=detector_position,
                )
            )
    return channels


class SyntheticKernelStream:
    """Deterministic Kernel-shaped telemetry generator for development and tests."""

    source_kind = "synthetic"

    def __init__(
        self,
        modules: int = 24,
        optical_rate: float = 4.75,
        eeg_rate: float = 500.0,
        eeg_channels: int = 30,
        seed: int = 11,
        realtime: bool = True,
    ) -> None:
        self.modules = modules
        self.optical_rate = optical_rate
        self.eeg_rate = eeg_rate
        self.eeg_channels = eeg_channels
        self.channels = synthetic_channels(modules)
        self.rng = np.random.default_rng(seed)
        self.realtime = realtime
        self.optical_index = 0
        self.eeg_index = 0
        self._started = time.monotonic()

    def _realtime_sample_target(self, rate: float) -> int:
        elapsed = max(0.0, time.monotonic() - self._started)
        # Include the t=0 sample, then match elapsed time as closely as integer
        # sample indices allow without fabricating extra samples on fast polls.
        return max(1, int(elapsed * rate) + 1)

    def _optical_chunk(self, n: int) -> tuple[np.ndarray, np.ndarray]:
        count = len(self.channels)
        out = np.full((n, count, 2, 3), -np.inf, dtype=np.float32)
        indices = self.optical_index + np.arange(n)
        times = indices / self.optical_rate
        self.optical_index += n
        channel_mod = np.array([channel.source_module for channel in self.channels])
        separations = np.array([channel.separation_mm for channel in self.channels])
        long_weight = np.clip((separations - 12.0) / 28.0, 0.15, 1.0)
        for c, channel in enumerate(self.channels):
            phase = channel.source_module * 0.37 + channel.detector_id * 0.19
            activation = 0.5 + 0.5 * np.sin(2 * np.pi * times / 28.0 + phase)
            slow = 1.0 + 0.018 * np.sin(2 * np.pi * times / 53.0 + phase)
            depth = long_weight[c]
            for wavelength in (0, 1):
                base_count = (1.8e5 if wavelength == 0 else 1.35e5) * (0.72 + 0.05 * (c % 7))
                physiology = 1.0 - (0.018 + 0.018 * depth) * activation
                noise = self.rng.normal(1.0, 0.006, n)
                out[:, c, wavelength, MOMENT_SUM] = base_count * slow * physiology * noise
                mean_base = 720.0 + 18.0 * (wavelength == 1) + 2.5 * (c % 5)
                out[:, c, wavelength, MOMENT_MEAN] = mean_base + (7.0 + 12.0 * depth) * activation
                variance_base = 8400.0 + 550.0 * (wavelength == 1) + 130.0 * (c % 6)
                out[:, c, wavelength, MOMENT_VARIANCE] = (
                    variance_base + (350.0 + 900.0 * depth) * activation
                )
        artifact = _artifact_envelope(times)
        artifact_gain = 0.75 + 0.5 * ((np.arange(count) * 13) % 9) / 8.0
        motion = artifact[:, None] * artifact_gain[None, :]
        out[:, :, :, MOMENT_SUM] *= 1.0 + 0.14 * motion[:, :, None]
        out[:, :, :, MOMENT_MEAN] += (35.0 * motion)[:, :, None]
        out[:, :, :, MOMENT_VARIANCE] *= 1.0 + 0.22 * motion[:, :, None]
        missing = (channel_mod >= self.modules) | (self.rng.random((n, count)) < 0.002)
        dropout_modules = (channel_mod % 6) == 2
        missing |= (artifact[:, None] > 0.55) & dropout_modules[None, :]
        out[missing] = -np.inf
        return times.astype(np.float64), out

    def _eeg_chunk(self, n: int) -> tuple[np.ndarray, np.ndarray]:
        indices = self.eeg_index + np.arange(n)
        times = indices / self.eeg_rate
        self.eeg_index += n
        eeg = np.full((n, 32, 2), -np.inf, dtype=np.float32)
        for channel in range(min(self.eeg_channels, 32)):
            theta = 9.0 * np.sin(2 * np.pi * 5.8 * times + channel * 0.13)
            alpha = 13.0 * np.sin(2 * np.pi * 10.0 * times + channel * 0.21)
            beta = 5.5 * np.sin(2 * np.pi * 20.0 * times + channel * 0.17)
            noise = self.rng.normal(0.0, 4.0 * (2.2 if channel == 4 else 1.0), n)
            artifact = _artifact_envelope(times)
            burst_gain = 0.75 + 0.5 * ((channel * 7) % 5) / 4.0
            burst = 110.0 * artifact * np.sin(2 * np.pi * 31.0 * times + channel * 0.37)
            eeg[:, channel, 0] = theta + alpha + beta + noise + burst * burst_gain
            base = 0.72 + 0.16 * np.sin(channel * 0.51)
            contact = base + self.rng.normal(0.0, 0.025, n) - 0.28 * artifact
            eeg[:, channel, 1] = np.clip(contact, 0.0, 1.0)
        return times.astype(np.float64), eeg

    def _retained(self, timestamps: np.ndarray) -> np.ndarray:
        retained = np.full((len(timestamps), 48), -1.0, dtype=np.float32)
        artifact = _artifact_envelope(timestamps)
        for module in range(self.modules):
            value = 0.78 + 0.16 * np.sin(timestamps / 31.0 + module * 0.41)
            if module % 5 == 2:
                value = value - 0.18 * artifact
            retained[:, module] = np.clip(value, 0.0, 1.0)
        return retained

    def read(self) -> TelemetryChunk:
        if self.realtime:
            optical_target = self._realtime_sample_target(self.optical_rate)
            eeg_target = self._realtime_sample_target(self.eeg_rate)
            optical_samples = max(0, optical_target - self.optical_index)
            eeg_samples = max(0, eeg_target - self.eeg_index)
        else:
            optical_samples = max(1, round(self.optical_rate / 2))
            duration = optical_samples / self.optical_rate
            eeg_samples = max(1, int(round(duration * self.eeg_rate)))
        optical_ts, moments = self._optical_chunk(optical_samples)
        eeg_ts, eeg = self._eeg_chunk(eeg_samples)
        return TelemetryChunk(
            optical_timestamps=optical_ts,
            moments=moments,
            eeg_timestamps=eeg_ts,
            eeg=eeg,
            retained_timestamps=optical_ts.copy(),
            retained=self._retained(optical_ts),
        )


def geometry_channels(locs: dict, max_separation_mm: float = 60.0) -> list[OpticalChannel]:
    """Build geometry-aware source-detector channels from `client.get_flow_locs()`.

    Kernel's documentation does not state the coordinate unit in the table. In
    practice head-space coordinate APIs commonly use metres while fNIRS
    separations are discussed in millimetres. Infer the scale from all finite
    pairwise distances so both representations produce millimetre metadata.
    """
    sources = locs.get("sources", {}) if isinstance(locs, dict) else {}
    detectors = locs.get("detectors", {}) if isinstance(locs, dict) else {}
    channels: list[OpticalChannel] = []

    def as_int_keyed(mapping):
        out = {}
        for key, value in mapping.items():
            try:
                out[int(key)] = np.asarray(value, dtype=float)
            except (TypeError, ValueError):
                continue
        return out

    source_map = as_int_keyed(sources)
    detector_map = as_int_keyed(detectors)
    raw_distances: list[float] = []
    for source_positions in source_map.values():
        for detector_positions in detector_map.values():
            for si in range(min(3, len(source_positions))):
                for di in range(min(6, len(detector_positions))):
                    distance = float(np.linalg.norm(source_positions[si] - detector_positions[di]))
                    if np.isfinite(distance) and distance > 0:
                        raw_distances.append(distance)
    scale = 1000.0 if raw_distances and float(np.median(raw_distances)) < 1.0 else 1.0

    def scaled_optode(position) -> tuple[float, float, float] | None:
        arr = np.asarray(position, dtype=float).reshape(-1) * scale
        if len(arr) < 3 or not np.isfinite(arr[:3]).all():
            return None
        return (float(arr[0]), float(arr[1]), float(arr[2]))

    for sm, source_positions in source_map.items():
        if sm < 0 or sm >= 48:
            continue
        for dm, detector_positions in detector_map.items():
            if dm < 0 or dm >= 48:
                continue
            for si in range(min(3, len(source_positions))):
                for di in range(min(6, len(detector_positions))):
                    distance = (
                        float(np.linalg.norm(source_positions[si] - detector_positions[di])) * scale
                    )
                    if np.isfinite(distance) and 0.0 < distance <= max_separation_mm:
                        source_position = scaled_optode(source_positions[si])
                        detector_position = scaled_optode(detector_positions[di])
                        channels.append(
                            OpticalChannel(
                                key=f"M{sm:02d}S{si}-M{dm:02d}D{di}",
                                source_module=sm,
                                source_id=si,
                                detector_module=dm,
                                detector_id=di,
                                separation_mm=distance,
                                source_position=source_position,
                                detector_position=detector_position,
                            )
                        )
    channels.sort(key=lambda c: (c.source_module, c.source_id, c.detector_module, c.detector_id))
    return channels


def fallback_short_channels(modules: Iterable[int]) -> list[OpticalChannel]:
    """Within-module channel fallback when probe geometry is unavailable."""
    channels: list[OpticalChannel] = []
    for module in sorted(set(int(m) for m in modules)):
        if not 0 <= module < 48:
            continue
        for source in range(3):
            for detector in range(6):
                channels.append(
                    OpticalChannel(
                        key=f"M{module:02d}S{source}-M{module:02d}D{detector}/short",
                        source_module=module,
                        source_id=source,
                        detector_module=module,
                        detector_id=detector,
                        separation_mm=10.0,
                    )
                )
    return channels


class KernelFlowStream:
    """Live Kernel Flow client behind the same non-blocking `read()` boundary.

    SDK callbacks run on SDK-managed threads. They only normalize and enqueue
    telemetry; the GUI thread owns buffering, metrics and visualization state.
    """

    source_kind = "kernel"

    def __init__(self, ws_addr: str | None = None, secret: str | None = None) -> None:
        try:
            from kernel.sdk import SdkClient
        except ImportError as exc:
            raise RuntimeError("kernel_sdk is not installed; run `uv sync` first") from exc

        kwargs = {}
        if ws_addr:
            kwargs["ws_addr"] = ws_addr
        if secret:
            kwargs["secret"] = secret
        self.client = SdkClient(**kwargs)
        self.errors: list[str] = []
        self._lock = threading.Lock()
        self._pending: list[TelemetryChunk] = []
        self._futures = []
        self._raw_moments: queue.Queue[tuple[np.ndarray, np.ndarray]] = queue.Queue(maxsize=4)
        self._converter_stop = threading.Event()
        self._converter_thread = threading.Thread(target=self._convert_loop, daemon=True)
        self._converter_thread.start()

        try:
            self.channels = geometry_channels(self.client.get_flow_locs())
        except Exception as exc:  # geometry may be unavailable while hardware boots
            self.errors.append(f"probe geometry unavailable: {exc}")
            self.channels = []
        if not self.channels:
            try:
                self.channels = fallback_short_channels(self.client.get_available_modules())
            except Exception as exc:
                self.errors.append(f"module discovery unavailable: {exc}")
        if not self.channels:
            self._converter_stop.set()
            self._converter_thread.join(timeout=1.0)
            self.client.stop()
            raise RuntimeError("no Kernel Flow optical channels discovered")
        try:
            self.eeg_channel_labels = list(self.client.get_eeg_channels())
        except Exception:
            self.eeg_channel_labels = []
        self._indices = np.array(
            [
                canonical_index(
                    channel.source_module,
                    channel.source_id,
                    channel.detector_module,
                    channel.detector_id,
                )
                for channel in self.channels
            ],
            dtype=np.int64,
        )
        self._subscribe()

    def _subscribe(self) -> None:
        try:
            self._futures.append(self.client.on_all_moments(self._on_moments))
        except Exception as exc:
            self._converter_stop.set()
            self._converter_thread.join(timeout=1.0)
            self.client.stop()
            raise RuntimeError(f"could not subscribe to Kernel moments: {exc}") from exc
        for subscribe, callback, label in (
            ("on_eeg", self._on_eeg, "EEG"),
            ("on_retained_channels", self._on_retained, "retained channels"),
            ("on_task", self._on_task, "task events"),
        ):
            try:
                self._futures.append(getattr(self.client, subscribe)(callback))
            except Exception as exc:
                self.errors.append(f"{label} unavailable: {exc}")

    def _convert_moments(self, data: np.ndarray) -> np.ndarray:
        """Convert SDK `(t,moment,wavelength,sm,si,dm,di)` to channel-major moments.

        Output shape is `(t, channel, wavelength, moment)`, matching the rest of
        the application. Missing values remain `-inf` as documented by the SDK.
        """
        arr = np.asarray(data, dtype=np.float32)
        if arr.ndim != 7 or arr.shape[1:] != (3, 2, 48, 3, 48, 6):
            raise ValueError(f"unexpected Kernel moments shape {arr.shape}")
        rearranged = np.transpose(arr, (0, 3, 4, 5, 6, 2, 1))
        flat = rearranged.reshape(arr.shape[0], -1, 2, 3)
        return flat[:, self._indices].copy()

    def _on_moments(self, timestamps, data) -> None:
        # Keep the SDK callback inexpensive as its documentation requires: copy
        # ownership of the small (~1 MB/sample) array, then convert on our
        # acquisition worker rather than blocking the next laser-pattern callback.
        payload = (np.asarray(timestamps, dtype=np.float64).copy(), np.asarray(data).copy())
        try:
            self._raw_moments.put_nowait(payload)
        except queue.Full:
            with suppress(queue.Empty):
                self._raw_moments.get_nowait()
            with suppress(queue.Full):
                self._raw_moments.put_nowait(payload)

    def _convert_loop(self) -> None:
        while not self._converter_stop.is_set():
            try:
                timestamps, data = self._raw_moments.get(timeout=0.1)
            except queue.Empty:
                continue
            try:
                converted = self._convert_moments(data)
                chunk = TelemetryChunk(optical_timestamps=timestamps, moments=converted)
            except Exception as exc:
                self.errors.append(f"moment conversion failed: {exc}")
                continue
            with self._lock:
                self._pending.append(chunk)

    def _on_eeg(self, timestamps, data) -> None:
        arr = np.asarray(data, dtype=np.float32)
        if arr.ndim != 3 or arr.shape[1:] != (32, 2):
            self.errors.append(f"unexpected EEG shape {arr.shape}")
            return
        with self._lock:
            self._pending.append(
                TelemetryChunk(eeg_timestamps=np.asarray(timestamps, dtype=np.float64), eeg=arr)
            )

    def _on_retained(self, timestamps, data) -> None:
        arr = np.asarray(data, dtype=np.float32)
        if arr.ndim != 2 or arr.shape[1] != 48:
            self.errors.append(f"unexpected retained-channel shape {arr.shape}")
            return
        with self._lock:
            self._pending.append(
                TelemetryChunk(
                    retained_timestamps=np.asarray(timestamps, dtype=np.float64), retained=arr
                )
            )

    def _on_task(self, timestamps, events) -> None:
        names = events.get("events", []) if isinstance(events, dict) else []
        values = events.get("values", []) if isinstance(events, dict) else []
        arr = np.asarray(timestamps)
        stream_stamp = float(arr[-1]) if len(arr) else None
        observed_at = time.time()
        converted = tuple(
            TelemetryEvent(
                timestamp=observed_at,
                name=str(name),
                value=str(value),
                source="kernel_task",
                stream_timestamp=stream_stamp,
            )
            for name, value in zip(names, values, strict=False)
        )
        if converted:
            with self._lock:
                self._pending.append(TelemetryChunk(events=converted))

    def read(self) -> TelemetryChunk:
        with self._lock:
            pending = self._pending
            self._pending = []
        return concatenate_chunks(pending, len(self.channels))

    # Device-control pass-throughs. The controller invokes these in worker
    # threads because they can block while kortex and the headset complete work.
    def initialize_offline(self):
        from kernel.sdk import CommandTarget

        return self.client.initialize_flow(target=CommandTarget.LocalOffline)

    def tune(self):
        from kernel.sdk import CommandTarget

        return self.client.tune(target=CommandTarget.LocalOffline)

    def lasers_on(self):
        return self.client.turn_lasers_on()

    def lasers_off(self):
        return self.client.turn_lasers_off()

    def start_offline_recording(self, subject_id: str, duration: float | None = None):
        return self.client.start_offline_recording(subject_id, duration=duration)

    def stop_offline_recording(self):
        return self.client.stop_offline_recording()

    def wait_for_offline_snirf(self, session_id: str, timeout: float = 300.0):
        return self.client.wait_for_offline_snirf(session_id, timeout=timeout)

    def flow_state(self) -> str:
        """Cached non-blocking Flow state string, or empty when unavailable."""
        try:
            state = self.client.flow_system_state
            return str(getattr(state, "value", state) or "")
        except Exception:
            return ""

    def close(self) -> None:
        for future in self._futures:
            with suppress(Exception):
                future.cancel()
        self._converter_stop.set()
        self._converter_thread.join(timeout=1.0)
        with suppress(Exception):
            self.client.stop()
