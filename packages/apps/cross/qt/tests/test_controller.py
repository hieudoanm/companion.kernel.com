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
