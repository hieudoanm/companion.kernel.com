"""Companion archive loading tests."""

import pytest

from kernel_companion.core.archive import ArchiveError, load_archive
from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.export import export_session
from kernel_companion.core.model import TelemetryEvent
from kernel_companion.core.stream import SyntheticKernelStream


def make_archive(tmp_path):
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=8)
    chunk = stream.read()
    buffer = TelemetryBuffer(len(stream.channels))
    buffer.append(chunk)
    buffer.add_event(
        TelemetryEvent(
            timestamp=1700000100.0,
            name="manual_marker",
            value="archive event",
            source="manual",
            session_time=3.5,
        )
    )
    return export_session(
        tmp_path,
        buffer,
        stream.channels,
        {"source": "test", "subject_id": "P01", "wavelengths_nm": [690.0, 905.0]},
    )


def test_load_archive_reconstructs_telemetry_channels_events_and_metadata(tmp_path):
    exported = make_archive(tmp_path)
    archive = load_archive(exported)
    assert archive.path == exported
    assert archive.moments.ndim == 4
    assert archive.moments.shape[1] == len(archive.channels)
    assert archive.eeg.ndim == 3
    assert archive.retained.ndim == 2
    assert len(archive.events) == 1
    assert archive.events[0].value == "archive event"
    assert archive.events[0].session_time == 3.5
    assert archive.summary["subject_id"] == "P01"
    assert "telemetry.npz" in archive.files
    assert "session.snirf" in archive.files
    assert "Kernel Companion session report" in archive.report_text
    assert archive.channels[0].source_position is not None
    chunk = archive.as_chunk()
    assert chunk.has_data
    assert len(chunk.events) == 1


def test_load_archive_reports_missing_files(tmp_path):
    exported = make_archive(tmp_path)
    (exported / "events.json").unlink()
    with pytest.raises(ArchiveError, match="missing events.json"):
        load_archive(exported)


def test_load_archive_rejects_inconsistent_channel_count(tmp_path):
    exported = make_archive(tmp_path)
    lines = (exported / "channels.tsv").read_text().splitlines()
    (exported / "channels.tsv").write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ArchiveError, match="inconsistent"):
        load_archive(exported)


def test_load_archive_rejects_missing_directory(tmp_path):
    with pytest.raises(ArchiveError, match="does not exist"):
        load_archive(tmp_path / "not-there")
