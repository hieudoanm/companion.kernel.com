"""QML-facing session controller.

The GUI thread owns visualization and buffer state. SDK callbacks only enqueue
samples in the acquisition layer; potentially blocking kortex/device operations
run in small worker threads and report back through a queued Qt signal.
"""

from __future__ import annotations

import json
import threading
import time
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

import numpy as np
from PySide6.QtCore import Property, QObject, QTimer, Signal, Slot

from kernel_companion.core.archive import ArchiveReplayStream, CompanionArchive, load_archive
from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.channel_inspector import (
    build_channel_inventory,
    channel_detail,
    filter_channel_inventory,
)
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
from kernel_companion.core.quality import build_quality_report, optical_motion_metrics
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
    metadataChanged = Signal()
    archiveChanged = Signal()
    channelsChanged = Signal()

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
        self._archive_path = ""
        self._archive_status = "No archive loaded"
        self._archive_metadata_model: list[dict[str, object]] = []
        self._archive_file_model: list[dict[str, object]] = []
        self._archive_report_text = ""
        self._channel_inventory: list[dict[str, object]] = []
        self._channel_model: list[dict[str, object]] = []
        self._channel_result_count = 0
        self._channel_query = ""
        self._channel_module = -1
        self._channel_separation_class = "all"
        self._channel_state = "all"
        self._selected_channel_index = -1
        self._selected_channel_detail: dict[str, object] = {}
        self._last_metrics_at = 0.0
        self._subject_id = "P01"
        self._operator_name = ""
        self._session_label = ""
        self._session_notes = ""
        self._wavelengths_nm = [690.0, 905.0]
        self._started_wallclock: float | None = None
        self._metadata_path = (
            Path.home() / "Documents" / "kernel-companion" / "session-metadata.json"
        )
        self._load_session_metadata()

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

    # ----- session metadata ----------------------------------------------------
    @Property(str, notify=metadataChanged)
    def subjectId(self) -> str:
        return self._subject_id

    @Property(str, notify=metadataChanged)
    def operatorName(self) -> str:
        return self._operator_name

    @Property(str, notify=metadataChanged)
    def sessionLabel(self) -> str:
        return self._session_label

    @Property(str, notify=metadataChanged)
    def sessionNotes(self) -> str:
        return self._session_notes

    @Property(str, notify=metadataChanged)
    def wavelengthsText(self) -> str:
        return ", ".join(f"{value:g}" for value in self._wavelengths_nm)

    # ----- archive-review properties --------------------------------------------
    @Property(str, notify=archiveChanged)
    def archivePath(self) -> str:
        return self._archive_path

    @Property(str, notify=archiveChanged)
    def archiveStatus(self) -> str:
        return self._archive_status

    @Property(list, notify=archiveChanged)
    def archiveMetadataModel(self) -> list:
        return self._archive_metadata_model

    @Property(list, notify=archiveChanged)
    def archiveFileModel(self) -> list:
        return self._archive_file_model

    @Property(str, notify=archiveChanged)
    def archiveReportText(self) -> str:
        return self._archive_report_text

    # ----- optical channel inspector properties ---------------------------------
    @Property(list, notify=channelsChanged)
    def channelInventoryModel(self) -> list:
        return self._channel_model

    @Property(int, notify=channelsChanged)
    def channelResultCount(self) -> int:
        return self._channel_result_count

    @Property(int, notify=channelsChanged)
    def selectedChannelIndex(self) -> int:
        return self._selected_channel_index

    @Property(dict, notify=channelsChanged)
    def selectedChannel(self) -> dict:
        return self._selected_channel_detail

    @staticmethod
    def _parse_wavelengths(text: str) -> list[float]:
        parts = text.replace(",", " ").split()
        try:
            values = [float(part) for part in parts]
        except ValueError:
            values = []
        values = [value for value in values if 500.0 <= value <= 1100.0]
        return values[:2] if len(values) >= 2 else [690.0, 905.0]

    def _load_session_metadata(self) -> None:
        try:
            payload = json.loads(self._metadata_path.read_text())
        except (OSError, json.JSONDecodeError):
            return
        self._subject_id = str(payload.get("subject_id") or self._subject_id)[:80]
        self._operator_name = str(payload.get("operator_name") or "")[:120]
        self._session_label = str(payload.get("session_label") or "")[:120]
        self._session_notes = str(payload.get("session_notes") or "")[:2000]
        wavelengths = payload.get("wavelengths_nm")
        if isinstance(wavelengths, list) and len(wavelengths) >= 2:
            try:
                parsed = [float(wavelengths[0]), float(wavelengths[1])]
            except (TypeError, ValueError):
                parsed = []
            if all(500.0 <= value <= 1100.0 for value in parsed):
                self._wavelengths_nm = parsed

    def _save_session_metadata(self) -> None:
        payload = {
            "subject_id": self._subject_id,
            "operator_name": self._operator_name,
            "session_label": self._session_label,
            "session_notes": self._session_notes,
            "wavelengths_nm": self._wavelengths_nm,
        }
        try:
            self._metadata_path.parent.mkdir(parents=True, exist_ok=True)
            self._metadata_path.write_text(json.dumps(payload, indent=2) + "\n")
        except OSError:
            pass

    @Slot(str, str, str, str, str)
    def setSessionMetadata(
        self,
        subject_id: str,
        operator_name: str,
        session_label: str,
        session_notes: str,
        wavelengths_text: str,
    ) -> None:
        """Update persisted export metadata from the Settings page."""
        self._subject_id = subject_id.strip()[:80] or "P01"
        self._operator_name = operator_name.strip()[:120]
        self._session_label = session_label.strip()[:120]
        self._session_notes = session_notes.strip()[:2000]
        self._wavelengths_nm = self._parse_wavelengths(wavelengths_text)
        self._save_session_metadata()
        self.metadataChanged.emit()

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
        self._refresh_channel_inspector(optical)
        self._update_geometry(optical, latest_retained)
        self._trend_markers = self._markers_for_trend()
        self.metricsChanged.emit()

    def _maybe_record_quality_alert(self) -> None:
        if self._source_kind == "archive":
            return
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

    # ----- optical channel inspector ---------------------------------------------
    def _default_channel_index(self) -> int:
        if not self._channel_inventory:
            return -1
        for row in self._channel_inventory:
            if row["separationClass"] == "long" and row["state"] in {"valid", "intermittent"}:
                return int(row["index"])
        return int(self._channel_inventory[0]["index"])

    def _refresh_channel_inspector(self, optical: np.ndarray) -> None:
        self._channel_inventory = build_channel_inventory(optical, self.stream.channels)
        matched = filter_channel_inventory(
            self._channel_inventory,
            query=self._channel_query,
            module=self._channel_module,
            separation_class=self._channel_separation_class,
            state=self._channel_state,
            limit=max(1, len(self._channel_inventory) + 1),
        )
        self._channel_result_count = len(matched)
        self._channel_model = matched[:160]
        if self._channel_inventory:
            valid_indices = {int(row["index"]) for row in self._channel_inventory}
            if self._selected_channel_index not in valid_indices:
                self._selected_channel_index = self._default_channel_index()
            try:
                self._selected_channel_detail = channel_detail(
                    optical, self.stream.channels, self._selected_channel_index
                )
            except (IndexError, TypeError):
                self._selected_channel_detail = {}
        else:
            self._selected_channel_index = -1
            self._selected_channel_detail = {}
        self.channelsChanged.emit()

    def _apply_channel_filter(self) -> None:
        optical_ts, optical = self.buffer.optical_window(180)
        del optical_ts
        self._refresh_channel_inspector(optical)

    # ----- archive review -------------------------------------------------------
    def _clear_archive_state(self, status: str = "No archive loaded") -> None:
        self._archive_path = ""
        self._archive_status = status
        self._archive_metadata_model = []
        self._archive_file_model = []
        self._archive_report_text = ""
        self.archiveChanged.emit()

    @staticmethod
    def _archive_rows(archive: CompanionArchive) -> list[dict[str, object]]:
        summary = archive.summary
        duration = 0.0
        if len(archive.optical_timestamps) > 1:
            duration = float(archive.optical_timestamps[-1] - archive.optical_timestamps[0])
        rows = [
            ("Subject", summary.get("subject_id") or "unknown"),
            ("Operator", summary.get("operator_name") or "not recorded"),
            ("Session label", summary.get("session_label") or "not recorded"),
            ("Original source", summary.get("source") or "unknown"),
            ("Optical samples", len(archive.optical_timestamps)),
            ("EEG samples", len(archive.eeg_timestamps)),
            ("Optical channels", len(archive.channels)),
            ("Events", len(archive.events)),
            ("Approximate duration", f"{duration:.1f} s"),
            (
                "Optical data availability",
                f"{float(summary.get('optical_data_availability_percent', 0.0)):.1f}%",
            ),
            (
                "SNIRF sidecar",
                "present" if "session.snirf" in archive.files else "not present",
            ),
        ]
        return [{"label": label, "value": str(value)} for label, value in rows]

    def _populate_archive_trends(self, archive: CompanionArchive) -> None:
        """Reconstruct static archive trends instead of showing a one-point live trace."""
        samples = len(archive.optical_timestamps)
        if samples < 2:
            return
        window = min(48, samples)
        step = max(1, samples // 40)
        ends = list(range(window, samples + 1, step))
        if not ends or ends[-1] != samples:
            ends.append(samples)
        origin = float(archive.optical_timestamps[0])
        for end in ends:
            optical = archive.moments[end - window : end]
            summary = summarize_optics(optical, archive.channels, None)
            self._response_trend.append(summary.long_response)
            self._response_times.append(float(archive.optical_timestamps[end - 1]) - origin)
            _series, optical_intensity, _burden = optical_motion_metrics(optical)
            self._artifact_trend.append(float(optical_intensity))
        self._response_trend = self._response_trend[-240:]
        self._response_times = self._response_times[-240:]
        self._artifact_trend = self._artifact_trend[-240:]
        self._trend_markers = self._markers_for_trend()

    def _adopt_archive(self, archive: CompanionArchive) -> None:
        old_stream = self.stream
        self.pause()
        self.stream = ArchiveReplayStream(archive)
        self.buffer = TelemetryBuffer(
            len(archive.channels),
            optical_capacity=max(720, len(archive.optical_timestamps)),
            eeg_capacity=max(8192, len(archive.eeg_timestamps)),
            retained_capacity=max(720, len(archive.retained_timestamps)),
        )
        self.buffer.append(archive.as_chunk())
        self._source_kind = "archive"
        self._running = False
        duration = 0.0
        if len(archive.optical_timestamps) > 1:
            duration = float(archive.optical_timestamps[-1] - archive.optical_timestamps[0])
        self._elapsed = max(duration, float(archive.summary.get("elapsed_seconds", 0.0) or 0.0))
        self._started_wallclock = None
        self._response_trend = []
        self._response_times = []
        self._trend_markers = []
        self._artifact_trend = []
        self._selected_channel_index = -1
        self._quality_alert_active = False
        self._archive_path = str(archive.path)
        self._archive_status = "Archive loaded — static review"
        self._archive_metadata_model = self._archive_rows(archive)
        self._archive_file_model = [{"name": name, "present": True} for name in archive.files]
        self._archive_report_text = archive.report_text
        self._hardware_status = "archive review"
        self._hardware_detail = str(archive.path)
        self._status = "Archive review — static inspection, no live playback"
        self._refresh_events()
        self._populate_archive_trends(archive)
        self._update_metrics()
        with suppress(Exception):
            old_stream.close()
        self.archiveChanged.emit()
        self.hardwareChanged.emit()
        self.stateChanged.emit()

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
            if label == "connect Kernel hardware" and not isinstance(
                self.stream, ArchiveReplayStream
            ):
                self._source_kind = "synthetic"
            if label == "load archive":
                self._archive_status = f"Could not load archive: {error}"
                self.archiveChanged.emit()
            self.hardwareChanged.emit()
            self.stateChanged.emit()
            return

        if label == "connect Kernel hardware":
            old_stream = self.stream
            self.stream = result
            self._source_kind = "kernel"
            self.buffer = TelemetryBuffer(len(self.stream.channels))
            self._elapsed = 0.0
            self._started_wallclock = None
            self._response_trend = []
            self._response_times = []
            self._trend_markers = []
            self._artifact_trend = []
            self._selected_channel_index = -1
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
            self._clear_archive_state("No archive loaded — live hardware connected")
        elif label == "load archive":
            self._adopt_archive(result)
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
        if self._source_kind == "archive":
            self._status = (
                "Archive review is static — return to synthetic or hardware for live streaming"
            )
            self.stateChanged.emit()
            return
        self._started_at = time.monotonic() - self._elapsed
        if self._elapsed <= 0.0:
            self._started_wallclock = time.time()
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
        if self._source_kind == "archive" and self._archive_path:
            self.loadArchive(self._archive_path)
            return
        self.pause()
        self.buffer.reset()
        self._elapsed = 0.0
        self._started_wallclock = None
        self._response_trend = []
        self._response_times = []
        self._trend_markers = []
        self._artifact_trend = []
        self._selected_channel_index = -1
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
        self._started_wallclock = None
        self._response_trend = []
        self._response_times = []
        self._trend_markers = []
        self._artifact_trend = []
        self._selected_channel_index = -1
        self._quality_alert_active = False
        self._refresh_events()
        self._source_kind = "synthetic"
        self._hardware_status = "synthetic"
        self._hardware_detail = "Deterministic Kernel-shaped telemetry; no hardware connected"
        self._status = "Synthetic Kernel telemetry"
        self._clear_archive_state("No archive loaded — synthetic live telemetry")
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
        subject = subject_id.strip() or self._subject_id or "P01"
        if stream:
            self._start_job("start recording", lambda: stream.start_offline_recording(subject))

    @Slot()
    def stopRecording(self) -> None:
        stream = self._kernel_stream()
        if stream:
            self._start_job("stop recording", stream.stop_offline_recording)

    @Slot(str, int, str, str)
    def setChannelFilter(self, query: str, module: int, separation_class: str, state: str) -> None:
        self._channel_query = query.strip()[:80]
        self._channel_module = int(module)
        self._channel_separation_class = separation_class if separation_class else "all"
        self._channel_state = state if state else "all"
        self._apply_channel_filter()

    @Slot(int)
    def selectChannel(self, index: int) -> None:
        valid_indices = {int(row["index"]) for row in self._channel_inventory}
        if int(index) not in valid_indices:
            return
        self._selected_channel_index = int(index)
        optical_ts, optical = self.buffer.optical_window(180)
        del optical_ts
        self._selected_channel_detail = channel_detail(
            optical, self.stream.channels, self._selected_channel_index
        )
        self.channelsChanged.emit()

    @Slot(str)
    def loadArchive(self, path: str) -> None:
        clean = path.strip().strip('"')
        if not clean:
            self._archive_status = "Enter a companion export directory path"
            self.archiveChanged.emit()
            return
        self._archive_status = "Loading archive…"
        self.archiveChanged.emit()
        if not self._start_job("load archive", lambda: load_archive(clean)):
            self._archive_status = (
                "Archive loading is busy; wait for the current operation to finish"
            )
            self.archiveChanged.emit()

    @Slot()
    def returnToSyntheticLive(self) -> None:
        self.useSynthetic()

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
            "subject_id": self._subject_id,
            "operator_name": self._operator_name,
            "session_label": self._session_label,
            "session_notes": self._session_notes,
            "wavelengths_nm": list(self._wavelengths_nm),
            "wavelength_note": (
                "Nominal Kernel Flow2 wavelengths; edit in Settings when exporting "
                "data from another hardware revision"
            ),
            "started_unix": self._started_wallclock or time.time(),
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
