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
