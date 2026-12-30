"""Session export tests."""

import json

import numpy as np

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.export import export_session
from kernel_companion.core.stream import SyntheticKernelStream


def test_export_session_writes_telemetry_and_metadata(tmp_path):
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=2)
    chunk = stream.read()
    buffer = TelemetryBuffer(len(stream.channels))
    buffer.append(chunk)
    out = export_session(tmp_path, buffer, stream.channels, {"source": "test"})
    assert (out / "telemetry.npz").exists()
    assert (out / "channels.tsv").read_text().count("\n") == len(stream.channels) + 1
    summary = json.loads((out / "summary.json").read_text())
    assert summary["source"] == "test"
    with np.load(out / "telemetry.npz") as data:
        assert data["moments"].shape[1] == len(stream.channels)
        assert data["eeg"].shape[1:] == (32, 2)
