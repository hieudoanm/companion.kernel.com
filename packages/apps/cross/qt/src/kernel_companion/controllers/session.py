"""QML-facing session controller.

The GUI thread owns visualization and buffer state. SDK callbacks only enqueue
samples in the acquisition layer; potentially blocking kortex/device operations
run in small worker threads and report back through a queued Qt signal.
"""

from __future__ import annotations

import threading
import time
from contextlib import suppress
from pathlib import Path

from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.export import export_session
from kernel_companion.core.metrics import (
    eeg_band_summary,
    eeg_display_series,
    eeg_quality,
    estimate_sampling_rate,
    module_quality_model,
    optical_display_series,
    summarize_optics,
)
from kernel_companion.core.model import TelemetryEvent
from kernel_companion.core.stream import KernelFlowStream, SyntheticKernelStream


class WorkerBridge(QObject):
    finished = Signal(str, object, object)


class SessionController(QObject):
    metricsChanged = Signal()
    stateChanged = Signal()
    hardwareChanged = Signal()
    exportChanged = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.stream = SyntheticKernelStream(realtime=True)
        self.buffer = TelemetryBuffer(len(self.stream.channels))
        self._running = False
        self._status = "Synthetic Kernel telemetry — connect hardware from Settings"
        self._elapsed = 0.0
        self._started_at = 0.0
        self._source_kind = "synthetic"
        self._hardware_status = "synthetic"
        self._hardware_detail = "No kortex connection active"
        self._laser_status = "unknown"
        self._flow_state = ""
        self._recording_status = "not recording"
        self._job_label = ""
        self._job_active = False
        self._lasers_on = False
        self._recording_session_id = ""
        self._last_export_path = ""
        self._sample_count = 0
        self._eeg_sample_count = 0
        self._optical_quality = 0.0
        self._coupling = 0.0
        self._active_modules = 0
        self._valid_channels = 0
        self._long_response = 0.0
        self._scalp_response = 0.0
        self._mean_time_shift = 0.0
        self._variance_shift = 0.0
        self._eeg_quality = 0.0
        self._optical_series: list[list[float]] = []
        self._eeg_series: list[list[float]] = []
        self._response_trend: list[float] = []
        self._band_model: list[dict[str, object]] = []
        self._module_model: list[dict[str, object]] = []
        self._last_metrics_at = 0.0

        self._worker_bridge = WorkerBridge(self)
        self._worker_bridge.finished.connect(self._job_finished)

        self.timer = QTimer(self)
        self.timer.setInterval(120)
        self.timer.timeout.connect(self._tick)

    # ----- state properties -------------------------------------------------
    @Property(bool, notify=stateChanged)
    def running(self) -> bool:
        return self._running

    @Property(float, notify=stateChanged)
    def elapsed(self) -> float:
        return self._elapsed

    @Property(str, notify=stateChanged)
    def status(self) -> str:
        return self._status

    @Property(str, notify=stateChanged)
    def sourceKind(self) -> str:
        return self._source_kind

    # ----- metric properties -------------------------------------------------
    @Property(float, notify=metricsChanged)
    def opticalQuality(self) -> float:
        return self._optical_quality

    @Property(float, notify=metricsChanged)
    def coupling(self) -> float:
        return self._coupling

    @Property(float, notify=metricsChanged)
    def eegQuality(self) -> float:
        return self._eeg_quality

    @Property(float, notify=metricsChanged)
    def longResponse(self) -> float:
        return self._long_response

    @Property(float, notify=metricsChanged)
    def scalpResponse(self) -> float:
        return self._scalp_response

    @Property(float, notify=metricsChanged)
    def meanTimeShift(self) -> float:
        return self._mean_time_shift

    @Property(float, notify=metricsChanged)
    def varianceShift(self) -> float:
        return self._variance_shift

    @Property(int, notify=metricsChanged)
    def activeModules(self) -> int:
        return self._active_modules

    @Property(int, notify=metricsChanged)
    def validChannels(self) -> int:
        return self._valid_channels

    @Property(int, notify=metricsChanged)
    def channelCount(self) -> int:
        return len(self.stream.channels)

    @Property(int, notify=metricsChanged)
    def sampleCount(self) -> int:
        return self._sample_count

    @Property(list, notify=metricsChanged)
    def opticalSeries(self) -> list:
        return self._optical_series

    @Property(list, notify=metricsChanged)
    def eegSeries(self) -> list:
        return self._eeg_series

    @Property(list, notify=metricsChanged)
    def responseTrend(self) -> list:
        return self._response_trend

    @Property(list, notify=metricsChanged)
    def bandModel(self) -> list:
        return self._band_model

    @Property(list, notify=metricsChanged)
    def moduleModel(self) -> list:
        return self._module_model

    # ----- hardware/export properties ---------------------------------------
    @Property(str, notify=hardwareChanged)
    def hardwareStatus(self) -> str:
        return self._hardware_status

    @Property(str, notify=hardwareChanged)
    def hardwareDetail(self) -> str:
        return self._hardware_detail

    @Property(str, notify=hardwareChanged)
    def flowState(self) -> str:
        return self._flow_state

    @Property(str, notify=hardwareChanged)
    def laserStatus(self) -> str:
        return self._laser_status

    @Property(str, notify=hardwareChanged)
    def recordingStatus(self) -> str:
        return self._recording_status

    @Property(bool, notify=hardwareChanged)
    def deviceBusy(self) -> bool:
        return self._job_active

    @Property(str, notify=exportChanged)
    def lastExportPath(self) -> str:
        return self._last_export_path

    # ----- acquisition loop ---------------------------------------------------
    def _tick(self) -> None:
        kernel_stream = self._kernel_stream()
        if kernel_stream:
            state = kernel_stream.flow_state()
            if state != self._flow_state:
                self._flow_state = state
                self.hardwareChanged.emit()
        try:
            chunk = self.stream.read()
            if chunk.has_data:
                self.buffer.append(chunk)
        except Exception as exc:
            self._status = f"Acquisition error: {exc}"
            self.stateChanged.emit()
            return
        now = time.monotonic()
        if self._running:
            self._elapsed = now - self._started_at
        if now - self._last_metrics_at >= 0.45:
            self._last_metrics_at = now
            self._update_metrics()
        self.stateChanged.emit()

    def _update_metrics(self) -> None:
        optical_ts, optical = self.buffer.optical_window(160)
        eeg_ts, eeg = self.buffer.eeg_window(2500)
        _retained_ts, retained = self.buffer.retained_window(8)
        latest_retained = retained[-1] if len(retained) else None
        summary = summarize_optics(optical, self.stream.channels, retained)
        self._sample_count = self.buffer.samples_written
        self._eeg_sample_count = self.buffer.eeg_samples_written
        self._optical_quality = summary.optical_quality
        self._coupling = summary.coupling
        self._active_modules = summary.active_modules
        self._valid_channels = summary.valid_channels
        self._long_response = summary.long_response
        self._scalp_response = summary.scalp_response
        self._mean_time_shift = summary.mean_time_shift
        self._variance_shift = summary.variance_shift
        self._eeg_quality = eeg_quality(eeg)
        self._optical_series = optical_display_series(optical, self.stream.channels)
        self._eeg_series = eeg_display_series(eeg)
        self._band_model = eeg_band_summary(eeg, sampling_rate=estimate_sampling_rate(eeg_ts))
        self._module_model = module_quality_model(latest_retained)
        if len(optical_ts):
            self._response_trend.append(self._long_response)
            self._response_trend = self._response_trend[-240:]
        self.metricsChanged.emit()

    # ----- worker management --------------------------------------------------
    def _start_job(self, label: str, operation) -> bool:
        if self._job_active:
            self._hardware_detail = f"Busy running {self._job_label}; wait for it to finish"
            self.hardwareChanged.emit()
            return False
        self._job_active = True
        self._job_label = label
        self._hardware_status = label
        self._hardware_detail = "Running…"
        self.hardwareChanged.emit()

        def run() -> None:
            try:
                result = operation()
                self._worker_bridge.finished.emit(label, result, None)
            except Exception as exc:  # worker boundary: report all hardware failures to GUI
                self._worker_bridge.finished.emit(label, None, exc)

        threading.Thread(target=run, daemon=True).start()
        return True

    def _job_finished(self, label: str, result: object, error: object) -> None:
        self._job_active = False
        self._job_label = ""
        if error is not None:
            self._hardware_status = f"{label} failed"
            self._hardware_detail = str(error)
            if label == "connect Kernel hardware":
                self._source_kind = "synthetic"
            self.hardwareChanged.emit()
            self.stateChanged.emit()
            return

        if label == "connect Kernel hardware":
            old_stream = self.stream
            self.stream = result
            self._source_kind = "kernel"
            self.buffer = TelemetryBuffer(len(self.stream.channels))
            self._hardware_status = "connected"
            detail = f"kortex connected · {len(self.stream.channels)} optical channels"
            if getattr(self.stream, "errors", None):
                detail += " · " + "; ".join(self.stream.errors[:2])
            self._hardware_detail = detail
            self._status = "Live Kernel Flow telemetry"
            with suppress(Exception):
                old_stream.close()
        elif label == "initialize offline":
            self._hardware_status = "initialized offline"
            self._hardware_detail = "Flow initialized with CommandTarget.LocalOffline"
        elif label == "tune":
            self._hardware_status = "tuned"
            self._hardware_detail = "Flow tuning completed"
        elif label == "lasers on":
            self._lasers_on = True
            self._laser_status = "on"
            self._hardware_status = "lasers on"
            self._hardware_detail = "Lasers are on — remember to turn them off"
        elif label == "lasers off":
            self._lasers_on = False
            self._laser_status = "off"
            self._hardware_status = "lasers off"
            self._hardware_detail = "Lasers are off"
        elif label == "start recording":
            self._recording_session_id = str(result)
            self._recording_status = f"recording · session {result}"
            self._hardware_status = "recording"
            self._hardware_detail = "Offline SNIRF recording is running locally"
        elif label == "stop recording":
            self._recording_status = "processing SNIRF"
            self._hardware_status = "processing recording"
            self._hardware_detail = "Waiting for kortex offline SNIRF pipeline"
            if self._recording_session_id:
                session_id = self._recording_session_id
                self._start_job(
                    "wait for SNIRF",
                    lambda: self.stream.wait_for_offline_snirf(session_id),
                )
        elif label == "wait for SNIRF":
            self._recording_status = f"SNIRF ready · {result}"
            self._hardware_status = "SNIRF ready"
            self._hardware_detail = str(result)
        elif label == "export session":
            self._last_export_path = str(result)
            self.exportChanged.emit()
        else:
            self._hardware_status = label
            self._hardware_detail = "Completed"
        self.hardwareChanged.emit()
        self.stateChanged.emit()

    def _kernel_stream(self) -> KernelFlowStream | None:
        return self.stream if isinstance(self.stream, KernelFlowStream) else None

    # ----- QML slots ------------------------------------------------------------
    @Slot()
    def start(self) -> None:
        if self._running:
            return
        self._started_at = time.monotonic() - self._elapsed
        self._running = True
        self._status = (
            "Streaming live Kernel telemetry"
            if self._source_kind == "kernel"
            else "Streaming synthetic Kernel telemetry"
        )
        self.timer.start()
        self.stateChanged.emit()

    @Slot()
    def pause(self) -> None:
        self._running = False
        self.timer.stop()
        self._status = "Paused"
        self.stateChanged.emit()

    @Slot()
    def stop(self) -> None:
        self.pause()

    @Slot()
    def reset(self) -> None:
        self.pause()
        self.buffer.reset()
        self._elapsed = 0.0
        self._response_trend = []
        self._status = "Reset — ready"
        self._update_metrics()
        self.stateChanged.emit()

    @Slot()
    def useSynthetic(self) -> None:
        if self._job_active:
            return
        self.pause()
        with suppress(Exception):
            self.stream.close()
        self.stream = SyntheticKernelStream(realtime=True)
        self.buffer = TelemetryBuffer(len(self.stream.channels))
        self._source_kind = "synthetic"
        self._hardware_status = "synthetic"
        self._hardware_detail = "Deterministic Kernel-shaped telemetry; no hardware connected"
        self._status = "Synthetic Kernel telemetry"
        self.hardwareChanged.emit()
        self.stateChanged.emit()
        self._update_metrics()

    @Slot()
    def connectKernel(self) -> None:
        if isinstance(self.stream, KernelFlowStream):
            self._hardware_detail = "Already connected to kortex"
            self.hardwareChanged.emit()
            return
        self.pause()
        self._start_job("connect Kernel hardware", KernelFlowStream)

    @Slot()
    def initializeOffline(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("initialize offline", stream.initialize_offline)

    @Slot()
    def tuneKernel(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("tune", stream.tune)

    @Slot()
    def lasersOn(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("lasers on", stream.lasers_on)

    @Slot()
    def lasersOff(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("lasers off", stream.lasers_off)

    @Slot(str)
    def startRecording(self, subject_id: str) -> None:
        stream = self._kernel_stream()
        subject = subject_id.strip() or "P01"
        if stream:
            self._start_job("start recording", lambda: stream.start_offline_recording(subject))

    @Slot()
    def stopRecording(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("stop recording", stream.stop_offline_recording)

    @Slot(str)
    def addMarker(self, label: str) -> None:
        timestamp = time.time()
        self.buffer.events.append(TelemetryEvent(timestamp, "manual_marker", label.strip()))
        self._status = f"Marker added: {label.strip() or 'manual marker'}"
        self.stateChanged.emit()

    @Slot()
    def exportSession(self) -> None:
        root = Path.home() / "Documents" / "kernel-companion" / "exports"
        metadata = {
            "source": self._source_kind,
            "created_by": "Kernel Companion 0.1.0",
            "elapsed_seconds": self._elapsed,
            "eeg_channel_labels": getattr(self.stream, "eeg_channel_labels", []),
        }
        # Buffer window methods return locked ordered copies, so export does
        # not tear rows while acquisition continues on the GUI thread.
        buffer = self.buffer
        channels = list(self.stream.channels)
        self._start_job(
            "export session",
            lambda: export_session(root, buffer, channels, metadata),
        )

    def shutdown(self) -> None:
        """Best-effort application-close cleanup; laser safety gets first priority."""
        self.timer.stop()
        stream = self._kernel_stream()
        if stream and self._lasers_on:
            with suppress(Exception):
                stream.lasers_off()
        with suppress(Exception):
            self.stream.close()
