"""Loading companion export archives for static local review."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from kernel_companion.core.model import OpticalChannel, TelemetryChunk, TelemetryEvent


class ArchiveError(ValueError):
    """Actionable archive-loading failure shown in the review UI."""


@dataclass(frozen=True)
class CompanionArchive:
    path: Path
    channels: list[OpticalChannel]
    optical_timestamps: np.ndarray
    moments: np.ndarray
    eeg_timestamps: np.ndarray
    eeg: np.ndarray
    retained_timestamps: np.ndarray
    retained: np.ndarray
    events: list[TelemetryEvent]
    summary: dict
    files: list[str]
    report_text: str = ""

    def as_chunk(self) -> TelemetryChunk:
        return TelemetryChunk(
            optical_timestamps=self.optical_timestamps,
            moments=self.moments,
            eeg_timestamps=self.eeg_timestamps,
            eeg=self.eeg,
            retained_timestamps=self.retained_timestamps,
            retained=self.retained,
            events=tuple(self.events),
        )


class ArchiveReplayStream:
    """Stream-shaped adapter exposing archived channel metadata to existing metrics."""

    def __init__(self, archive: CompanionArchive) -> None:
        self.archive = archive
        self.channels = archive.channels
        self.eeg_channel_labels = archive.summary.get("eeg_channel_labels", [])
        self.errors: list[str] = []

    def read(self) -> TelemetryChunk:
        return TelemetryChunk(moments=np.empty((0, len(self.channels), 2, 3), dtype=np.float32))

    def close(self) -> None:
        return None


def _finite_position(values: list[str]) -> tuple[float, float, float] | None:
    try:
        position = tuple(float(value) for value in values[:3])
    except (TypeError, ValueError):
        return None
    if len(position) < 3 or not all(math.isfinite(value) for value in position):
        return None
    return position


def _load_channels(path: Path) -> list[OpticalChannel]:
    try:
        with path.open(newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
    except OSError as exc:
        raise ArchiveError(f"Could not read channels.tsv: {exc}") from exc
    if not rows:
        raise ArchiveError("channels.tsv is empty or missing channel rows")
    required = {
        "key",
        "source_module",
        "source_id",
        "detector_module",
        "detector_id",
        "separation_mm",
    }
    missing = required - set(rows[0])
    if missing:
        raise ArchiveError(
            f"channels.tsv is missing required columns: {', '.join(sorted(missing))}"
        )
    channels: list[OpticalChannel] = []
    try:
        for index, row in enumerate(rows):
            channels.append(
                OpticalChannel(
                    key=row["key"] or f"archive-channel-{index}",
                    source_module=int(row["source_module"]),
                    source_id=int(row["source_id"]),
                    detector_module=int(row["detector_module"]),
                    detector_id=int(row["detector_id"]),
                    separation_mm=float(row["separation_mm"]),
                    source_position=_finite_position(
                        [
                            row.get("source_x_mm", ""),
                            row.get("source_y_mm", ""),
                            row.get("source_z_mm", ""),
                        ]
                    ),
                    detector_position=_finite_position(
                        [
                            row.get("detector_x_mm", ""),
                            row.get("detector_y_mm", ""),
                            row.get("detector_z_mm", ""),
                        ]
                    ),
                )
            )
    except (TypeError, ValueError) as exc:
        raise ArchiveError(
            f"channels.tsv contains invalid numeric channel metadata: {exc}"
        ) from exc
    return channels


def _load_events(path: Path) -> list[TelemetryEvent]:
    try:
        payload = json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise ArchiveError(f"events.json is not valid JSON: {exc}") from exc
    except OSError as exc:
        raise ArchiveError(f"Could not read events.json: {exc}") from exc
    if not isinstance(payload, list):
        raise ArchiveError("events.json must contain a list of event objects")
    events: list[TelemetryEvent] = []
    for index, row in enumerate(payload):
        if not isinstance(row, dict) or "timestamp" not in row or "name" not in row:
            raise ArchiveError(f"events.json row {index + 1} is not a valid event object")
        try:
            events.append(
                TelemetryEvent(
                    timestamp=float(row["timestamp"]),
                    name=str(row["name"]),
                    value=str(row.get("value") or ""),
                    source=str(row.get("source") or "archive"),
                    session_time=(
                        None
                        if row.get("session_seconds") is None
                        else float(row.get("session_seconds"))
                    ),
                    stream_timestamp=(
                        None
                        if row.get("stream_timestamp") is None
                        else float(row.get("stream_timestamp"))
                    ),
                )
            )
        except (TypeError, ValueError) as exc:
            raise ArchiveError(f"events.json row {index + 1} has invalid timing values") from exc
    return events


def load_archive(root: str | Path) -> CompanionArchive:
    """Load and validate a companion export directory."""
    path = Path(root).expanduser()
    if not path.exists():
        raise ArchiveError(f"Archive path does not exist: {path}")
    if not path.is_dir():
        raise ArchiveError(f"Archive path is not a directory: {path}")
    required = ["telemetry.npz", "channels.tsv", "events.json", "summary.json"]
    missing = [name for name in required if not (path / name).exists()]
    if missing:
        raise ArchiveError("Archive is incomplete; missing " + ", ".join(missing) + f" in {path}")

    try:
        with np.load(path / "telemetry.npz", allow_pickle=False) as telemetry:
            arrays = {name: telemetry[name] for name in telemetry.files}
    except Exception as exc:
        raise ArchiveError(f"telemetry.npz could not be opened: {exc}") from exc
    for name in (
        "optical_timestamps",
        "moments",
        "eeg_timestamps",
        "eeg",
        "retained_timestamps",
        "retained",
    ):
        if name not in arrays:
            raise ArchiveError(f"telemetry.npz is missing required array `{name}`")

    optical_timestamps = np.asarray(arrays["optical_timestamps"], dtype=np.float64)
    moments = np.asarray(arrays["moments"], dtype=np.float32)
    eeg_timestamps = np.asarray(arrays["eeg_timestamps"], dtype=np.float64)
    eeg = np.asarray(arrays["eeg"], dtype=np.float32)
    retained_timestamps = np.asarray(arrays["retained_timestamps"], dtype=np.float64)
    retained = np.asarray(arrays["retained"], dtype=np.float32)
    if moments.ndim != 4 or moments.shape[2:] != (2, 3):
        raise ArchiveError(
            "telemetry.npz moments must have shape time × channel × wavelength(2) × moment(3)"
        )
    if len(optical_timestamps) != moments.shape[0]:
        raise ArchiveError("optical_timestamps length does not match the moments time dimension")
    if eeg.ndim != 3 or len(eeg_timestamps) != eeg.shape[0]:
        raise ArchiveError("EEG timestamps do not match the EEG time dimension")
    if retained.ndim != 2 or len(retained_timestamps) != retained.shape[0]:
        raise ArchiveError("retained timestamps do not match the retained-quality time dimension")

    channels = _load_channels(path / "channels.tsv")
    if len(channels) != moments.shape[1]:
        raise ArchiveError(
            f"channels.tsv contains {len(channels)} channels but moments contain "
            f"{moments.shape[1]}; archive files are inconsistent"
        )
    events = _load_events(path / "events.json")
    try:
        summary = json.loads((path / "summary.json").read_text())
    except json.JSONDecodeError as exc:
        raise ArchiveError(f"summary.json is not valid JSON: {exc}") from exc
    if not isinstance(summary, dict):
        raise ArchiveError("summary.json must contain a JSON object")
    report_path = path / "report.md"
    report_text = ""
    if report_path.exists():
        try:
            report_text = report_path.read_text()[:12000]
        except OSError:
            report_text = ""
    files = sorted(item.name for item in path.iterdir() if item.is_file())
    return CompanionArchive(
        path=path,
        channels=channels,
        optical_timestamps=optical_timestamps,
        moments=moments,
        eeg_timestamps=eeg_timestamps,
        eeg=eeg,
        retained_timestamps=retained_timestamps,
        retained=retained,
        events=events,
        summary=summary,
        files=files,
        report_text=report_text,
    )
