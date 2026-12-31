"""Session export tests."""

import json

import numpy as np

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.export import export_session
from kernel_companion.core.model import TelemetryEvent
from kernel_companion.core.stream import SyntheticKernelStream


def test_export_session_writes_telemetry_and_metadata(tmp_path):
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=2)
    chunk = stream.read()
    buffer = TelemetryBuffer(len(stream.channels))
    buffer.append(chunk)
    buffer.add_event(
        TelemetryEvent(
            timestamp=1700000000.0,
            name="manual_marker",
            value="task onset",
            source="manual",
            session_time=12.5,
        )
    )
    out = export_session(tmp_path, buffer, stream.channels, {"source": "test"})
    assert (out / "telemetry.npz").exists()
    assert (out / "session.snirf").exists()
    assert (out / "report.md").exists()
    assert (out / "channels.tsv").read_text().count("\n") == len(stream.channels) + 1
    summary = json.loads((out / "summary.json").read_text())
    assert summary["source"] == "test"
    assert summary["events"] == 1
    assert summary["snirf"]["path"] == "session.snirf"
    assert summary["snirf"]["error"] is None
    events = json.loads((out / "events.json").read_text())
    assert events[0]["session_seconds"] == 12.5
    assert events[0]["source"] == "manual"
    assert events[0]["stream_timestamp"] is None
    header = (out / "channels.tsv").read_text().splitlines()[0]
    assert "source_x_mm" in header
    assert "detector_z_mm" in header
    with np.load(out / "telemetry.npz") as data:
        assert data["moments"].shape[1] == len(stream.channels)
        assert data["eeg"].shape[1:] == (32, 2)
        assert data["source_positions_mm"].shape == (len(stream.channels), 3)
        assert data["detector_positions_mm"].shape == (len(stream.channels), 3)
        assert np.isfinite(data["source_positions_mm"]).all()
