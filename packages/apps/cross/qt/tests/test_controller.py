"""Controller behavior tests that do not require Kernel hardware."""

import time

from kernel_companion.controllers.session import SessionController


def wait_for(predicate, timeout=2.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        # QTimer callbacks run in the Qt event loop, so the wait must pump it.
        from PySide6.QtWidgets import QApplication

        QApplication.processEvents()
        time.sleep(0.02)
    return False


def test_controller_synthetic_tick_updates_metrics(qapp):
    controller = SessionController()
    try:
        controller.start()
        assert wait_for(lambda: controller.sampleCount > 0)
        controller.pause()
        assert controller.validChannels > 0
        assert controller.channelCount > 0
        assert controller.sourceKind == "synthetic"
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_marker_has_active_session_time_and_model(qapp):
    controller = SessionController()
    try:
        controller.start()
        assert wait_for(lambda: controller.sampleCount > 0)
        controller.addMarker("task onset")
        events = controller.buffer.events_snapshot()
        assert len(events) == 1
        event = events[0]
        assert event.name == "manual_marker"
        assert event.value == "task onset"
        assert event.source == "manual"
        assert event.session_time is not None
        assert 0.0 <= event.session_time <= controller.elapsed + 0.2
        assert controller.eventCount == 1
        assert controller.eventModel[0]["label"] == "task onset"
        assert controller.eventModel[0]["timeLabel"] == "00:00"
        assert wait_for(lambda: len(controller.trendMarkers) == 1)
        assert 0.0 <= controller.trendMarkers[0]["x"] <= 1.0
        controller.pause()
        paused_elapsed = controller.elapsed
        controller.addMarker("paused review")
        paused_event = controller.buffer.events_snapshot()[-1]
        assert abs(paused_event.session_time - paused_elapsed) < 0.25
        controller.reset()
        assert controller.eventCount == 0
        assert controller.eventModel == []
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_exposes_geometry_and_module_selection(qapp):
    controller = SessionController()
    try:
        controller.start()
        assert wait_for(lambda: len(controller.geometryModel) == 24)
        assert len(controller.separationModel) == 5
        assert controller.geometryStatus == "synthetic probe-space layout"
        assert controller.selectedModule == 0
        assert "M00" in controller.selectedModuleSummary
        controller.selectModule(3)
        assert controller.selectedModule == 3
        assert "M03" in controller.selectedModuleSummary
        controller.selectModule(999)
        assert controller.selectedModule == 3
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_exposes_quality_and_artifact_state(qapp):
    controller = SessionController()
    try:
        controller.start()
        assert wait_for(lambda: controller.sampleCount > 0)
        assert 0.0 <= controller.opticalMotionIntensity <= 100.0
        assert 0.0 <= controller.opticalMotionBurden <= 100.0
        assert 0.0 <= controller.opticalDataAvailability <= 100.0
        assert controller.opticalIntermittentChannels >= 0
        assert 0.0 <= controller.eegArtifactIntensity <= 100.0
        assert 0.0 <= controller.eegArtifactBurden <= 100.0
        assert controller.eegFlatChannels >= 0
        assert controller.eegNoisyChannels >= 0
        assert controller.eegLowContactChannels >= 0
        assert controller.alertModel
        assert {"severity", "title", "detail"} <= set(controller.alertModel[0])
        assert wait_for(lambda: len(controller.artifactTrend) > 0)
        controller.reset()
        assert controller.artifactTrend == []
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_quality_alert_event_edges_and_rearms(qapp):
    controller = SessionController()
    try:
        controller._optical_motion_intensity = 80.0
        controller._maybe_record_quality_alert()
        controller._maybe_record_quality_alert()
        events = controller.buffer.events_snapshot()
        assert len(events) == 1
        assert events[0].name == "quality_alert"
        assert events[0].source == "quality"
        assert "optical motion" in events[0].value
        assert events[0].session_time is not None

        controller._optical_motion_intensity = 0.0
        controller._optical_motion_burden = 0.0
        controller._maybe_record_quality_alert()
        controller._eeg_artifact_intensity = 60.0
        controller._maybe_record_quality_alert()
        events = controller.buffer.events_snapshot()
        assert len(events) == 2
        assert "EEG artifact" in events[-1].value
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_session_metadata_persists_and_reaches_export(qapp, tmp_path, monkeypatch):
    import kernel_companion.controllers.session as session_module

    controller = SessionController()
    try:
        controller._metadata_path = tmp_path / "metadata.json"
        controller.setSessionMetadata(
            "P42", "Test Operator", "Oddball pilot", "artifact note", "690 850"
        )
        assert controller.subjectId == "P42"
        assert controller.operatorName == "Test Operator"
        assert controller.sessionLabel == "Oddball pilot"
        assert controller.sessionNotes == "artifact note"
        assert controller.wavelengthsText == "690, 850"
        assert controller._metadata_path.exists()

        captured = {}

        def fake_export(root, buffer, channels, metadata):
            captured.update(metadata)
            return tmp_path / "export"

        monkeypatch.setattr(session_module, "export_session", fake_export)
        controller.exportSession()
        assert wait_for(lambda: bool(captured))
        assert captured["subject_id"] == "P42"
        assert captured["operator_name"] == "Test Operator"
        assert captured["session_label"] == "Oddball pilot"
        assert captured["session_notes"] == "artifact note"
        assert captured["wavelengths_nm"] == [690.0, 850.0]
        assert "started_unix" in captured
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_loads_archive_for_static_review_and_returns_to_synthetic(qapp, tmp_path):
    from kernel_companion.core.buffer import TelemetryBuffer
    from kernel_companion.core.export import export_session
    from kernel_companion.core.model import TelemetryEvent
    from kernel_companion.core.stream import SyntheticKernelStream

    stream = SyntheticKernelStream(modules=2, realtime=False, seed=10)
    chunk = stream.read()
    buffer = TelemetryBuffer(len(stream.channels))
    buffer.append(chunk)
    buffer.add_event(
        TelemetryEvent(
            timestamp=1700000200.0,
            name="manual_marker",
            value="review me",
            source="manual",
            session_time=2.0,
        )
    )
    exported = export_session(tmp_path, buffer, stream.channels, {"source": "test"})

    controller = SessionController()
    try:
        controller.loadArchive(str(exported))
        assert wait_for(lambda: controller.sourceKind == "archive", timeout=4.0)
        assert controller.archivePath == str(exported)
        assert controller.archiveStatus == "Archive loaded — static review"
        assert controller.sampleCount > 0
        assert controller.channelCount == len(stream.channels)
        assert controller.eventCount == 1
        assert controller.eventModel[0]["label"] == "review me"
        assert controller.archiveMetadataModel
        assert controller.archiveFileModel
        assert "Kernel Companion session report" in controller.archiveReportText
        assert len(controller.responseTrend) > 1
        assert len(controller.artifactTrend) > 1
        archived_event_count = controller.eventCount
        controller._update_metrics()
        assert controller.eventCount == archived_event_count
        assert not controller.running
        controller.start()
        assert not controller.running
        controller.returnToSyntheticLive()
        assert controller.sourceKind == "synthetic"
        assert controller.archivePath == ""
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_bad_archive_path_reports_actionable_error(qapp, tmp_path):
    controller = SessionController()
    try:
        controller.loadArchive(str(tmp_path / "missing"))
        assert wait_for(lambda: "Could not load archive" in controller.archiveStatus)
        assert "does not exist" in controller.archiveStatus
        assert controller.sourceKind == "synthetic"
    finally:
        controller.shutdown()
        controller.deleteLater()


def test_controller_channel_inspector_filter_and_selection(qapp):
    controller = SessionController()
    try:
        controller.start()
        assert wait_for(lambda: len(controller.channelInventoryModel) > 0)
        assert controller.channelResultCount >= len(controller.channelInventoryModel)
        assert controller.selectedChannelIndex >= 0
        detail = controller.selectedChannel
        assert detail["index"] == controller.selectedChannelIndex
        assert len(detail["redSeries"]) > 0
        assert len(detail["infraredSeries"]) == len(detail["redSeries"])

        controller.setChannelFilter("s1 long", -1, "long", "all")
        assert controller.channelResultCount > 0
        assert all(
            row["source"] == 1 and row["separationClass"] == "long"
            for row in controller.channelInventoryModel
        )
        selected = controller.channelInventoryModel[0]["index"]
        controller.selectChannel(selected)
        assert controller.selectedChannelIndex == selected
        assert controller.selectedChannel["separationClass"] == "long"
        controller.setChannelFilter("definitely-no-such-channel", -1, "all", "all")
        assert controller.channelResultCount == 0
        assert controller.channelInventoryModel == []
    finally:
        controller.shutdown()
        controller.deleteLater()
