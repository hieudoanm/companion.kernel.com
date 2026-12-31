"""Local-first session export."""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.model import OpticalChannel


def _position_array(channels: list[OpticalChannel], attribute: str) -> np.ndarray:
    positions = np.full((len(channels), 3), np.nan, dtype=np.float32)
    for index, channel in enumerate(channels):
        value = getattr(channel, attribute)
        if value is not None:
            positions[index] = np.asarray(value, dtype=np.float32)[:3]
    return positions


def export_session(
    root: str | Path,
    buffer: TelemetryBuffer,
    channels: list[OpticalChannel],
    metadata: dict,
) -> Path:
    """Write compressed telemetry and interoperable sidecar metadata."""
    root = Path(root).expanduser()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = root / f"kernel-companion-session-{stamp}"
    suffix = 1
    while out.exists():
        suffix += 1
        out = root / f"kernel-companion-session-{stamp}-{suffix}"
    out.mkdir(parents=True)

    optical_ts, moments = buffer.optical_window()
    eeg_ts, eeg = buffer.eeg_window()
    retained_ts, retained = buffer.retained_window()
    np.savez_compressed(
        out / "telemetry.npz",
        optical_timestamps=optical_ts,
        moments=moments.astype(np.float32),
        eeg_timestamps=eeg_ts,
        eeg=eeg.astype(np.float32),
        retained_timestamps=retained_ts,
        retained=retained.astype(np.float32),
        channel_keys=np.array([channel.key for channel in channels]),
        source_positions_mm=_position_array(channels, "source_position"),
        detector_positions_mm=_position_array(channels, "detector_position"),
    )
    with (out / "channels.tsv").open("w") as fh:
        fh.write(
            "key\tsource_module\tsource_id\tdetector_module\tdetector_id\tseparation_mm\t"
            "source_x_mm\tsource_y_mm\tsource_z_mm\tdetector_x_mm\tdetector_y_mm\tdetector_z_mm\n"
        )
        for channel in channels:
            source = channel.source_position or (math.nan, math.nan, math.nan)
            detector = channel.detector_position or (math.nan, math.nan, math.nan)
            fh.write(
                f"{channel.key}\t{channel.source_module}\t{channel.source_id}\t"
                f"{channel.detector_module}\t{channel.detector_id}\t{channel.separation_mm:.3f}\t"
                f"{source[0]:.3f}\t{source[1]:.3f}\t{source[2]:.3f}\t"
                f"{detector[0]:.3f}\t{detector[1]:.3f}\t{detector[2]:.3f}\n"
            )
    events = [
        {
            "timestamp": event.timestamp,
            "session_seconds": event.session_time,
            "stream_timestamp": event.stream_timestamp,
            "name": event.name,
            "value": event.value,
            "source": event.source,
        }
        for event in buffer.events_snapshot()
    ]
    (out / "events.json").write_text(json.dumps(events, indent=2) + "\n")
    summary = {
        **metadata,
        "format": {
            "moments": (
                "time × channel × wavelength(red,infrared) × "
                "moment(photon_count,mean_time_ps,variance_ps2)"
            ),
            "eeg": "time × channel × data_type(voltage_microvolts,contact_quality_fraction)",
            "retained": "time × module fraction passing Kernel quality checks",
            "positions": (
                "source/detector_positions_mm are probe-space endpoint coordinates when available; "
                "they are not anatomical or cortical source locations"
            ),
        },
        "optical_samples": int(len(optical_ts)),
        "eeg_samples": int(len(eeg_ts)),
        "channels": len(channels),
        "events": len(events),
        "event_time_convention": metadata.get(
            "event_time_convention",
            "timestamp is UNIX epoch seconds; session_seconds is active acquisition time",
        ),
        "note": (
            "TD-fNIRS moments are exported without claiming hemoglobin conversion "
            "or source localization."
        ),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return out
