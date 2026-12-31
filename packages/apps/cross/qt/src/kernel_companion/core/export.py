"""Local-first session export."""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

from kernel_companion.core.buffer import TelemetryBuffer
from kernel_companion.core.model import OpticalChannel
from kernel_companion.core.snirf import write_snirf


def _position_array(channels: list[OpticalChannel], attribute: str) -> np.ndarray:
    positions = np.full((len(channels), 3), np.nan, dtype=np.float32)
    for index, channel in enumerate(channels):
        value = getattr(channel, attribute)
        if value is not None:
            positions[index] = np.asarray(value, dtype=np.float32)[:3]
    return positions


def _markdown_cell(value: object) -> str:
    """Keep user-entered event text inside one Markdown table cell."""
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def write_report(path: str | Path, summary: dict, events: list[dict]) -> Path:
    """Write an operator-readable Markdown report alongside machine-readable files."""
    path = Path(path)
    quality = summary.get("quality", {}) or {}
    lines = [
        "# Kernel Companion session report",
        "",
        "## Acquisition",
        "",
        f"- Subject: `{summary.get('subject_id') or 'unknown'}`",
        f"- Operator: `{summary.get('operator_name') or 'not recorded'}`",
        f"- Session label: `{summary.get('session_label') or 'not recorded'}`",
        f"- Source: `{summary.get('source', 'unknown')}`",
        f"- Export date UTC: `{summary.get('created_at', 'unknown')}`",
        f"- Active duration: {float(summary.get('elapsed_seconds', 0.0) or 0.0):.1f} s",
        f"- Optical samples: {summary.get('optical_samples', 0)}",
        f"- EEG samples: {summary.get('eeg_samples', 0)}",
        f"- Optical channels: {summary.get('channels', 0)}",
        f"- Events: {summary.get('events', 0)}",
    ]
    notes = summary.get("session_notes")
    if notes:
        lines.extend(["", "## Session notes", "", str(notes)])
    motion_burden = quality.get("motion_burden", summary.get("optical_motion_burden_percent", 0.0))
    data_availability = quality.get(
        "data_availability", summary.get("optical_data_availability_percent", 0.0)
    )
    eeg_burden = quality.get("eeg_artifact_burden", summary.get("eeg_artifact_burden_percent", 0.0))
    alerts = quality.get("alerts", summary.get("quality_alerts", [])) or []
    lines.extend(
        [
            "",
            "## Data integrity and artifact quality",
            "",
            f"- Optical motion burden: {float(motion_burden):.3f}%",
            f"- Optical data availability: {float(data_availability):.3f}%",
            f"- EEG artifact burden: {float(eeg_burden):.3f}%",
            f"- Active alerts at export: {len(alerts)}",
        ]
    )
    lines.extend(
        [
            "",
            "## Geometry and channel composition",
            "",
            f"- Geometry status: {summary.get('geometry_status', 'unknown')}",
            f"- Long-separation channels (≥20 mm): {summary.get('long_channels', 0)}",
            f"- Short-separation channels (<20 mm): {summary.get('short_channels', 0)}",
            "- Positions are probe-space measurement coordinates, not anatomical locations.",
        ]
    )
    lines.extend(["", "## Events", ""])
    if events:
        lines.extend(["| Session time (s) | Name | Value | Source |", "| ---: | --- | --- | --- |"])
        for event in events[:80]:
            session_time = event.get("session_seconds")
            rendered = "—" if session_time is None else f"{float(session_time):.3f}"
            lines.append(
                f"| {rendered} | {_markdown_cell(event.get('name', ''))} | "
                f"{_markdown_cell(event.get('value', ''))} | "
                f"{_markdown_cell(event.get('source', ''))} |"
            )
        if len(events) > 80:
            lines.append(f"\n*{len(events) - 80} additional events are available in events.json.*")
    else:
        lines.append("No session events were recorded.")
    lines.extend(
        [
            "",
            "## Files",
            "",
            (
                "- `telemetry.npz` — compressed optical, EEG, retained-quality, geometry, "
                "and channel arrays."
            ),
            "- `channels.tsv` — channel endpoint definitions and probe-space positions.",
            "- `events.json` — wall-clock, active-session, and stream event timing.",
            "- `summary.json` — machine-readable acquisition and export metadata.",
            "- `session.snirf` — standards-oriented SNIRF TD-fNIRS moment export, when generated.",
        ]
    )
    snirf_info = summary.get("snirf", {}) or {}
    if snirf_info.get("error"):
        lines.extend(["", f"SNIRF generation warning: `{snirf_info['error']}`"])
    lines.extend(
        [
            "",
            "## Interpretation boundaries",
            "",
            "This export preserves TD-fNIRS moments, EEG voltage/contact-quality data, "
            "probe geometry, "
            "quality annotations, and event timing. It does not by itself establish validated "
            "hemoglobin concentration changes, diagnostic biomarkers, cortical source "
            "localization, "
            "or neurofeedback efficacy.",
            "",
        ]
    )
    path.write_text("\n".join(lines))
    return path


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
    summary.setdefault("created_at", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    snirf_error = None
    try:
        write_snirf(
            out / "session.snirf",
            optical_ts,
            moments,
            channels,
            buffer.events_snapshot(),
            metadata=metadata,
            eeg_timestamps=eeg_ts,
            eeg=eeg,
        )
    except Exception as exc:  # keep the portable archive usable if HDF5 writing fails
        snirf_error = str(exc)
    summary["snirf"] = {
        "path": "session.snirf" if snirf_error is None else None,
        "error": snirf_error,
        "convention": (
            "SNIRF dataType 301 moment measurements; mean time converted to seconds and "
            "variance to seconds squared"
        ),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    write_report(out / "report.md", summary, events)
    return out
