"""QML-facing session controller.

The GUI thread owns visualization and buffer state. SDK callbacks only enqueue
samples in the acquisition layer; potentially blocking kortex/device operations
run in small worker threads and report back through a queued Qt signal.
"""

from __future__ import annotations

import threading
import time
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

import numpy as np
from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.export import export_session
from kernel_companion.core.geometry import module_geometry_model, separation_histogram
from kernel_companion.core.metrics import (
    channel_validity,
    eeg_band_summary,
    eeg_display_series,
    eeg_quality,
    estimate_sampling_rate,
    module_quality_model,
    optical_display_series,
    summarize_optics,
)
from kernel_companion.core.model import TelemetryEvent
from kernel_companion.core.quality import build_quality_report
from kernel_companion.core.stream import KernelFlowStream, SyntheticKernelStream


class WorkerBridge(QObject):
    finished = Signal(str, object, object)


class SessionController(QObject):
    metricsChanged = Signal()
    stateChanged = Signal()
    hardwareChanged = Signal()
    exportChanged = Signal()
    eventsChanged = Signal()
    geometryChanged = Signal()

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
        self._optical_rate = 0.0
        self._eeg_rate = 0.0
        self._optical_quality = 0.0
        self._coupling = 0.0
        self._active_modules = 0
        self._valid_channels = 0
        self._long_channels = 0
        self._short_channels = 0
        self._long_response = 0.0
        self._scalp_response = 0.0
        self._mean_time_shift = 0.0
        self._variance_shift = 0.0
        self._eeg_quality = 0.0
        self._optical_series: list[list[float]] = []
        self._eeg_series: list[list[float]] = []
        self._response_trend: list[float] = []
        self._response_times: list[float] = []
        self._trend_markers: list[dict[str, object]] = []
        self._band_model: list[dict[str, object]] = []
        self._module_model: list[dict[str, object]] = []
        self._event_model: list[dict[str, object]] = []
        self._event_count = 0
        self._geometry_model: list[dict[str, object]] = []
        self._separation_model: list[dict[str, object]] = []
        self._geometry_status = "Probe geometry not ready"
        self._selected_module = 0
        self._selected_module_summary = "No module selected"
        self._optical_motion_intensity = 0.0
        self._optical_motion_burden = 0.0
        self._optical_data_availability = 0.0
        self._optical_intermittent_channels = 0
        self._eeg_artifact_intensity = 0.0
        self._eeg_artifact_burden = 0.0
        self._eeg_flat_channels = 0
        self._eeg_noisy_channels = 0
        self._eeg_low_contact_channels = 0
        self._alert_model: list[dict[str, object]] = []
        self._artifact_trend: list[float] = []
        self._quality_alert_active = False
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

    @Property(int, notify=metricsChanged)
    def eegSampleCount(self) -> int:
        return self._eeg_sample_count

    @Property(float, notify=metricsChanged)
    def opticalRate(self) -> float:
        return self._optical_rate

    @Property(float, notify=metricsChanged)
    def eegRate(self) -> float:
        return self._eeg_rate

    @Property(int, notify=metricsChanged)
    def longChannels(self) -> int:
        return self._long_channels

    @Property(int, notify=metricsChanged)
    def shortChannels(self) -> int:
        return self._short_channels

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
    def trendMarkers(self) -> list:
        return self._trend_markers

    @Property(list, notify=metricsChanged)
    def bandModel(self) -> list:
        return self._band_model

    @Property(list, notify=metricsChanged)
    def moduleModel(self) -> list:
        return self._module_model

    # ----- quality/artifact properties -----------------------------------------
    @Property(float, notify=metricsChanged)
    def opticalMotionIntensity(self) -> float:
        return self._optical_motion_intensity

    @Property(float, notify=metricsChanged)
    def opticalMotionBurden(self) -> float:
        return self._optical_motion_burden

    @Property(float, notify=metricsChanged)
    def opticalDataAvailability(self) -> float:
        return self._optical_data_availability

    @Property(int, notify=metricsChanged)
    def opticalIntermittentChannels(self) -> int:
        return self._optical_intermittent_channels

    @Property(float, notify=metricsChanged)
    def eegArtifactIntensity(self) -> float:
        return self._eeg_artifact_intensity

    @Property(float, notify=metricsChanged)
    def eegArtifactBurden(self) -> float:
        return self._eeg_artifact_burden

    @Property(int, notify=metricsChanged)
    def eegFlatChannels(self) -> int:
        return self._eeg_flat_channels

    @Property(int, notify=metricsChanged)
    def eegNoisyChannels(self) -> int:
        return self._eeg_noisy_channels

    @Property(int, notify=metricsChanged)
    def eegLowContactChannels(self) -> int:
        return self._eeg_low_contact_channels

    @Property(list, notify=metricsChanged)
    def alertModel(self) -> list:
        return self._alert_model

    @Property(list, notify=metricsChanged)
    def artifactTrend(self) -> list:
        return self._artifact_trend

    @Property(list, notify=eventsChanged)
    def eventModel(self) -> list:
        return self._event_model

    @Property(int, notify=eventsChanged)
    def eventCount(self) -> int:
        return self._event_count

    # ----- geometry properties ------------------------------------------------
    @Property(list, notify=geometryChanged)
    def geometryModel(self) -> list:
        return self._geometry_model

    @Property(list, notify=geometryChanged)
    def separationModel(self) -> list:
        return self._separation_model

    @Property(str, notify=geometryChanged)
    def geometryStatus(self) -> str:
        return self._geometry_status

    @Property(int, notify=geometryChanged)
    def selectedModule(self) -> int:
        return self._selected_module

    @Property(str, notify=geometryChanged)
    def selectedModuleSummary(self) -> str:
        return self._selected_module_summary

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

    # ----- events and session timing -------------------------------------------
    def _current_elapsed(self) -> float:
        if self._running:
            return max(0.0, time.monotonic() - self._started_at)
        return max(0.0, self._elapsed)

    def _with_session_time(self, event: TelemetryEvent) -> TelemetryEvent:
        if event.session_time is not None:
            return event
        return replace(event, session_time=self._current_elapsed())

    @staticmethod
    def _time_label(seconds: float) -> str:
        total = max(0, int(seconds))
        return f"{total // 60:02d}:{total % 60:02d}"

    def _refresh_events(self) -> None:
        events = self.buffer.events_snapshot()
        model: list[dict[str, object]] = []
        for event in events[-12:][::-1]:
            session_time = float(event.session_time or 0.0)
            label = event.value or event.name
            model.append(
                {
                    "name": event.name,
                    "value": event.value,
                    "label": label,
                    "source": event.source,
                    "sessionTime": session_time,
                    "timeLabel": self._time_label(session_time),
                }
            )
        if model != self._event_model or len(events) != self._event_count:
            self._event_model = model
            self._event_count = len(events)
            self.eventsChanged.emit()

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
            if chunk.events:
                chunk.events = tuple(self._with_session_time(event) for event in chunk.events)
            if chunk.has_data:
                self.buffer.append(chunk)
                if chunk.events:
                    self._refresh_events()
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
        self._long_channels = summary.long_channels
        self._short_channels = summary.short_channels
        self._long_response = summary.long_response
        self._scalp_response = summary.scalp_response
        self._mean_time_shift = summary.mean_time_shift
        self._variance_shift = summary.variance_shift
        self._eeg_quality = eeg_quality(eeg)
        self._optical_rate = estimate_sampling_rate(optical_ts, default=0.0)
        self._eeg_rate = estimate_sampling_rate(eeg_ts, default=0.0)
        self._optical_series = optical_display_series(optical, self.stream.channels)
        self._eeg_series = eeg_display_series(eeg)
        self._band_model = eeg_band_summary(
            eeg, sampling_rate=estimate_sampling_rate(eeg_ts, default=500.0)
        )
        self._module_model = module_quality_model(latest_retained)
        quality = build_quality_report(optical, eeg)
        self._optical_motion_intensity = quality.optical_motion_intensity
        self._optical_motion_burden = quality.optical_motion_burden
        self._optical_data_availability = quality.optical_data_availability
        self._optical_intermittent_channels = quality.optical_intermittent_channels
        self._eeg_artifact_intensity = quality.eeg_artifact_intensity
        self._eeg_artifact_burden = quality.eeg_artifact_burden
        self._eeg_flat_channels = quality.eeg_flat_channels
        self._eeg_noisy_channels = quality.eeg_noisy_channels
        self._eeg_low_contact_channels = quality.eeg_low_contact_channels
        self._alert_model = [dict(row) for row in quality.alerts]
        self._maybe_record_quality_alert()
        if len(optical_ts):
            artifact_score = max(
                quality.optical_motion_intensity,
                quality.eeg_artifact_intensity,
            )
            self._artifact_trend.append(float(artifact_score))
            self._artifact_trend = self._artifact_trend[-240:]
        if len(optical_ts):
            self._response_trend.append(self._long_response)
            self._response_times.append(self._current_elapsed())
            self._response_trend = self._response_trend[-240:]
            self._response_times = self._response_times[-240:]
        self._update_geometry(optical, latest_retained)
        self._trend_markers = self._markers_for_trend()
        self.metricsChanged.emit()

    def _maybe_record_quality_alert(self) -> None:
        optical_critical = (
            self._optical_motion_intensity >= 65.0 or self._optical_motion_burden >= 25.0
        )
        eeg_critical = self._eeg_artifact_intensity >= 45.0 or self._eeg_artifact_burden >= 10.0
        if not (optical_critical or eeg_critical):
            if (
                self._optical_motion_intensity < 20.0
                and self._optical_motion_burden < 2.0
                and self._eeg_artifact_intensity < 20.0
                and self._eeg_artifact_burden < 1.0
            ):
                self._quality_alert_active = False
            return
        if self._quality_alert_active:
            return
        modalities = []
        if optical_critical:
            modalities.append("optical motion")
        if eeg_critical:
            modalities.append("EEG artifact")
        label = " + ".join(modalities) + " detected"
        self.buffer.add_event(
            TelemetryEvent(
                timestamp=time.time(),
                name="quality_alert",
                value=label,
                source="quality",
                session_time=self._current_elapsed(),
            )
        )
        self._quality_alert_active = True
        self._refresh_events()
        self._trend_markers = self._markers_for_trend()

    def _markers_for_trend(self) -> list[dict[str, object]]:
        if len(self._response_times) < 2:
            return []
        start = self._response_times[0]
        end = self._response_times[-1]
        duration = max(end - start, 1e-6)
        markers = []
        for event in self.buffer.events_snapshot()[-10:]:
            if event.session_time is None or not start <= event.session_time <= end:
                continue
            markers.append(
                {
                    "x": float((event.session_time - start) / duration),
                    "label": event.value or event.name,
                    "timeLabel": self._time_label(event.session_time),
                }
            )
        return markers

    def _update_geometry(self, optical: np.ndarray, latest_retained: np.ndarray | None) -> None:
        validity = channel_validity(optical) if len(optical) else None
        model = module_geometry_model(self.stream.channels, latest_retained, validity)
        self._geometry_model = model
        self._separation_model = separation_histogram(self.stream.channels)
        positioned = sum(1 for row in model if row.get("positioned"))
        if self._source_kind == "synthetic":
            self._geometry_status = "synthetic probe-space layout"
        elif positioned:
            self._geometry_status = "SDK probe-coordinate projection"
        else:
            self._geometry_status = "nominal module-index layout"
        available = {int(row["module"]) for row in model}
        if self._selected_module not in available and available:
            self._selected_module = min(available)
        self._update_selected_module_summary()
        self.geometryChanged.emit()

    def _update_selected_module_summary(self) -> None:
        row = next(
            (item for item in self._geometry_model if int(item["module"]) == self._selected_module),
            None,
        )
        if row is None:
            self._selected_module_summary = "No module selected"
            return
        self._selected_module_summary = (
            f"M{self._selected_module:02d} · {float(row['quality']) * 100.0:.0f}% retained · "
            f"{int(row['validChannels'])}/{int(row['channels'])} valid links · "
            f"mean {float(row['meanSeparation']):.1f} mm"
        )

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
            self._elapsed = 0.0
            self._response_trend = []
            self._response_times = []
            self._trend_markers = []
            self._artifact_trend = []
            self._quality_alert_active = False
            self._refresh_events()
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
        if self._running:
            self._elapsed = self._current_elapsed()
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
        self._response_times = []
        self._trend_markers = []
        self._artifact_trend = []
        self._quality_alert_active = False
        self._status = "Reset — ready"
        self._refresh_events()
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
        self._elapsed = 0.0
        self._response_trend = []
        self._response_times = []
        self._trend_markers = []
        self._artifact_trend = []
        self._quality_alert_active = False
        self._refresh_events()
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

    @Slot(int)
    def selectModule(self, module: int) -> None:
        if module == self._selected_module:
            return
        available = {int(row["module"]) for row in self._geometry_model}
        if available and module not in available:
            return
        self._selected_module = int(module)
        self._update_selected_module_summary()
        self.geometryChanged.emit()

    @Slot(str)
    def addMarker(self, label: str) -> None:
        clean = label.strip() or "manual marker"
        self.buffer.add_event(
            TelemetryEvent(
                timestamp=time.time(),
                name="manual_marker",
                value=clean,
                source="manual",
                session_time=self._current_elapsed(),
            )
        )
        self._refresh_events()
        self._trend_markers = self._markers_for_trend()
        self._status = f"Marker added at {self._time_label(self._current_elapsed())}: {clean}"
        self.metricsChanged.emit()
        self.stateChanged.emit()

    @Slot()
    def exportSession(self) -> None:
        root = Path.home() / "Documents" / "kernel-companion" / "exports"
        metadata = {
            "source": self._source_kind,
            "created_by": "Kernel Companion 0.1.0",
            "elapsed_seconds": self._elapsed,
            "event_count": len(self.buffer.events_snapshot()),
            "event_time_convention": (
                "timestamp is UNIX epoch seconds; session_seconds is active acquisition time "
                "excluding pauses; stream_timestamp preserves the device clock when present"
            ),
            "geometry_status": self._geometry_status,
            "estimated_optical_rate_hz": self._optical_rate,
            "estimated_eeg_rate_hz": self._eeg_rate,
            "long_channels": self._long_channels,
            "short_channels": self._short_channels,
            "optical_motion_burden_percent": self._optical_motion_burden,
            "optical_data_availability_percent": self._optical_data_availability,
            "eeg_artifact_burden_percent": self._eeg_artifact_burden,
            "quality_alerts": self._alert_model,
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
