"""Test-retest reliability of condition-contrast topographies across repeated sessions.

The analysis is leakage-immune by construction: it never uses class labels, block order or
timing. It asks a simpler question that any clinical-monitoring or foundation-model use case
depends on — is a person's condition contrast similar to itself across sessions, and more similar
than to other people?
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path
from typing import Any

import numpy as np

from kernel_cognitive_aging_fm.features import (
    MOMENTS,
    block_responses,
    contrast_topography,
    correlation_per_moment,
    preprocess_moments,
)


def extract_topography(recording, channel_list, conditions, skip, cache_dir, force=False):
    """Extract (and cache) the contrast-ready block responses for one recording.

    Returns a dict of per-condition arrays; only the small (channel, wavelength, moment)
    responses are cached, never the raw signals.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{recording.id}_skip{skip:g}.npz"
    if cache_file.exists() and not force:
        with np.load(cache_file) as loaded:
            return {condition: loaded[condition] for condition in conditions}
    signals = recording.load()
    with warnings.catch_warnings():
        # Fully missing channels are expected in aligned data; their NaN statistics are fine.
        warnings.simplefilter("ignore", RuntimeWarning)
        aligned = preprocess_moments(signals.align(channel_list).astype(np.float64))
        responses = block_responses(aligned, signals.time, signals.events, conditions, skip)
    np.savez(cache_file, **responses)
    return responses


def select_repeated_participants(recordings_table, task, split, max_participants, seed):
    """Participants with at least two sessions of `task`, deterministic under `seed`."""
    table = recordings_table[recordings_table["task"] == task]
    if split:
        table = table[table["split"].isin([split] if isinstance(split, str) else split)]
    counts = table.groupby("participant_id").size()
    repeated = counts[counts >= 2].index.to_numpy()
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(repeated))
    chosen = repeated[order]
    if max_participants:
        chosen = chosen[:max_participants]
    return sorted(chosen)


def _pairwise_summary(correlations: list[dict[str, float]]) -> dict[str, Any]:
    out: dict[str, Any] = {"n_pairs": len(correlations)}
    for moment in MOMENTS:
        values = [c[moment] for c in correlations if np.isfinite(c[moment])]
        out[moment] = {
            "mean": float(np.mean(values)) if values else float("nan"),
            "std": float(np.std(values)) if values else float("nan"),
            "n": len(values),
        }
    return out


def mask_topography(topography: np.ndarray) -> np.ndarray:
    """Binary observed/missing pattern of a topography, same shape."""
    return np.where(np.isfinite(topography), 1.0, 0.0)


def common_channel_mask(topographies) -> np.ndarray:
    """Boolean mask over channels finite in every topography, shape (channels, 1, 1).

    A channel counts as common only if it is finite at both wavelengths and all moments in
    every topography, so restricted correlations never depend on dropout patterns.
    """
    finite = None
    for topography in topographies:
        channel_finite = np.isfinite(topography).all(axis=(1, 2))
        finite = channel_finite if finite is None else (finite & channel_finite)
    return finite[:, None, None]


def restrict_to_channels(topography: np.ndarray, channel_mask: np.ndarray) -> np.ndarray:
    """Copy of a topography with channels outside the mask set to NaN."""
    out = topography.copy()
    out[~np.broadcast_to(channel_mask, topography.shape)] = np.nan
    return out


def fingerprinting_report(within_pairs):
    """For each participant's second-session topography, rank first-session matches.

    Identification accuracy is the fraction of participants whose own first session is the
    nearest match. Chance level is 1 / n_participants.
    """
    by_moment: dict[str, Any] = {}
    participants = sorted(within_pairs)
    n = len(participants)
    for moment in MOMENTS:
        correct = 0
        evaluated = 0
        for probe in participants:
            probe_topo = within_pairs[probe]["sessions"][1]["topography"]
            scores = []
            for candidate in participants:
                cand_topo = within_pairs[candidate]["sessions"][0]["topography"]
                corr = correlation_per_moment(probe_topo, cand_topo)[moment]
                scores.append((corr, candidate))
            finite = [(c, p) for c, p in scores if np.isfinite(c)]
            if len(finite) < 2:
                continue
            evaluated += 1
            best = max(finite)[1]
            correct += int(best == probe)
        by_moment[moment] = {
            "identification_accuracy": correct / evaluated if evaluated else float("nan"),
            "evaluated": evaluated,
            "participants": n,
            "chance": 1.0 / n if n else float("nan"),
        }
    return by_moment


def analyze_restriction(within_pairs, channel_mask) -> dict[str, Any]:
    """Within/between/discriminability/fingerprinting after NaN-masking channels."""
    restricted = {
        participant: {
            "sessions": [
                {"topography": restrict_to_channels(session["topography"], channel_mask)}
                for session in pair["sessions"]
            ]
        }
        for participant, pair in within_pairs.items()
    }
    within = [
        correlation_per_moment(pair["sessions"][0]["topography"], pair["sessions"][1]["topography"])
        for pair in restricted.values()
    ]
    first = {
        participant: pair["sessions"][0]["topography"] for participant, pair in restricted.items()
    }
    participants = sorted(first)
    between = []
    for i, left in enumerate(participants):
        for right in participants[i + 1 :]:
            between.append(correlation_per_moment(first[left], first[right]))
    within_summary = _pairwise_summary(within)
    between_summary = _pairwise_summary(between)
    discriminability = {}
    for moment in MOMENTS:
        w = within_summary[moment]["mean"]
        b = between_summary[moment]["mean"]
        discriminability[moment] = {
            "within_minus_between": w - b if np.isfinite(w) and np.isfinite(b) else float("nan")
        }
    return {
        "n_channels": int(channel_mask.sum()),
        "within_person": within_summary,
        "between_person": between_summary,
        "discriminability": discriminability,
        "fingerprinting": fingerprinting_report(restricted),
    }


def run_reliability(
    task: str,
    condition_a: str,
    condition_b: str,
    *,
    split: str | None = None,
    max_participants: int | None = None,
    seed: int = 0,
    skip: float = 5.0,
    cache_dir: str | Path = "data/kernel-cache",
    topo_cache_dir: str | Path = "data/topo-cache",
    short_max_mm: float = 15.0,
    long_min_mm: float = 30.0,
) -> dict[str, Any]:
    """Run the full analysis. Downloads only the SNIRF files of the selected participants."""
    import kernel_open_datasets as kod

    recordings = kod.load_recordings("KernelCo/cognitive-aging", task=task, cache_dir=cache_dir)
    participants = select_repeated_participants(
        recordings.table, task, split, max_participants, seed
    )
    if len(participants) < 3:
        raise ValueError(f"need at least 3 repeated participants, got {len(participants)}")
    selection = recordings.query("participant_id in @participants")
    channel_list = selection.channel_list()
    selection.download()

    # Extraction, one participant at a time; sessions sorted so the pairing is deterministic.
    by_id = {recording.id: recording for recording in selection}
    within_pairs: dict[str, Any] = {}
    for participant in participants:
        rows = selection.table[selection.table["participant_id"] == participant].sort_values(
            "session_id"
        )
        sessions = []
        for row in rows.head(2).itertuples():
            recording = by_id[row.recording_id]
            responses = extract_topography(
                recording, channel_list, sorted({condition_a, condition_b}), skip, topo_cache_dir
            )
            sessions.append(
                {
                    "recording_id": row.recording_id,
                    "session_id": str(row.session_id),
                    "topography": contrast_topography(responses, condition_a, condition_b),
                }
            )
        within_pairs[participant] = {"sessions": sessions}

    # Within-person correlations.
    within = [
        correlation_per_moment(pair["sessions"][0]["topography"], pair["sessions"][1]["topography"])
        for pair in within_pairs.values()
    ]

    # Between-person correlations on first sessions only, so every pair is independent.
    first_sessions = {
        participant: pair["sessions"][0]["topography"]
        for participant, pair in within_pairs.items()
    }
    participants_sorted = sorted(first_sessions)
    between = []
    for i, left in enumerate(participants_sorted):
        for right in participants_sorted[i + 1 :]:
            between.append(
                correlation_per_moment(first_sessions[left], first_sessions[right])
            )

    within_summary = _pairwise_summary(within)
    between_summary = _pairwise_summary(between)
    discriminability = {}
    for moment in MOMENTS:
        w = within_summary[moment]["mean"]
        b = between_summary[moment]["mean"]
        discriminability[moment] = {
            "within_minus_between": w - b if np.isfinite(w) and np.isfinite(b) else float("nan")
        }

    fingerprint = fingerprinting_report(within_pairs)

    # Control 1: fingerprinting from the binary dropout pattern alone. If this matches the
    # signal-based accuracy, the "fingerprint" is measurement leakage, not physiology.
    mask_pairs = {
        participant: {
            "sessions": [
                {"topography": mask_topography(session["topography"])}
                for session in pair["sessions"]
            ]
        }
        for participant, pair in within_pairs.items()
    }
    mask_within = [
        correlation_per_moment(pair["sessions"][0]["topography"], pair["sessions"][1]["topography"])
        for pair in mask_pairs.values()
    ]
    mask_first = {
        participant: pair["sessions"][0]["topography"] for participant, pair in mask_pairs.items()
    }
    mask_between = []
    mask_participants = sorted(mask_first)
    for i, left in enumerate(mask_participants):
        for right in mask_participants[i + 1 :]:
            mask_between.append(correlation_per_moment(mask_first[left], mask_first[right]))
    mask_fingerprint = fingerprinting_report(mask_pairs)

    # Control 2: recompute everything on channels that are fully observed in every recording,
    # so correlation never reflects which channels survived quality checks.
    all_topographies = [
        session["topography"] for pair in within_pairs.values() for session in pair["sessions"]
    ]
    cmask = common_channel_mask(all_topographies)
    common_analysis = analyze_restriction(within_pairs, cmask)

    # Physiology control: short-separation channels (superficial, systemic physiology) versus
    # long-separation channels (brain-sensitive), each intersected with the common channels.
    separations = channel_list["separation"].to_numpy()
    short_mask = cmask & (separations[:, None, None] <= short_max_mm)
    long_mask = cmask & (separations[:, None, None] >= long_min_mm)
    separation_analysis = {}
    if short_mask.sum() >= 20:
        separation_analysis["short"] = analyze_restriction(within_pairs, short_mask)
    if long_mask.sum() >= 20:
        separation_analysis["long"] = analyze_restriction(within_pairs, long_mask)
    separation_analysis["note"] = (
        f"short <= {short_max_mm:g} mm (scalp/systemic-dominated), long >= {long_min_mm:g} mm "
        "(brain-sensitive), both within fully observed channels. If fingerprinting is as strong "
        "on short as on long channels, the stable signal is systemic or artifactual rather than "
        "brain-specific; stronger long-channel stability indicates brain physiology."
    )

    # Age analysis: is within-person stability itself age-dependent? Report per-participant
    # values so the midlife-reorganization hypothesis can be tested without re-downloading.
    age_rows = []
    for participant, pair in within_pairs.items():
        row = selection.table[selection.table["participant_id"] == participant].iloc[0]
        corr = correlation_per_moment(
            pair["sessions"][0]["topography"], pair["sessions"][1]["topography"]
        )
        age_rows.append({"participant_id": participant, "age": float(row["age"]), **corr})
    age_analysis: dict[str, Any] = {"per_participant": age_rows}
    for moment in MOMENTS:
        finite = [r for r in age_rows if np.isfinite(r[moment])]
        if len(finite) >= 5:
            ages = np.array([r["age"] for r in finite])
            values = np.array([r[moment] for r in finite])
            centered_a = ages - ages.mean()
            centered_v = values - values.mean()
            denom = float(np.sqrt((centered_a**2).sum() * (centered_v**2).sum()))
            age_analysis[moment] = {
                "stability_age_correlation": float((centered_a * centered_v).sum() / denom)
                if denom > 0
                else float("nan"),
                "n": len(finite),
            }

    return {
        "task": task,
        "contrast": f"{condition_a} - {condition_b}",
        "skip_seconds": skip,
        "split": split,
        "participants": len(within_pairs),
        "shared_channels": int(len(channel_list)),
        "downloaded_mb": round(float(selection.table["snirf_size"].sum() / 1e6), 1),
        "within_person": within_summary,
        "between_person": between_summary,
        "discriminability": discriminability,
        "fingerprinting": fingerprint,
        "controls": {
            "dropout_mask": {
                "within_person": _pairwise_summary(mask_within),
                "between_person": _pairwise_summary(mask_between),
                "fingerprinting": mask_fingerprint,
                "note": (
                    "Fingerprinting from the binary observed/missing channel pattern alone, with "
                    "no signal values. High accuracy here means dropout patterns are stable and "
                    "person-specific; signal-based fingerprinting must exceed this control. "
                    "Constant masks (no dropout at all) yield undefined correlations."
                ),
            },
            "common_channels": {
                **common_analysis,
                "note": (
                    "Same analysis restricted to channels fully observed in every recording. "
                    "Fingerprinting here cannot be driven by dropout patterns; if it survives, "
                    "the topography carries stable person-specific signal."
                ),
            },
            "separation": separation_analysis,
        },
        "age_analysis": age_analysis,
        "interpretation": (
            "within_person should exceed between_person if the contrast topography is a stable "
            "individual trait. identification_accuracy above chance means the topography is a "
            "fingerprint. Compare moments: if mean/variance are noise-dominated their values "
            "will be lower than sum; if they carry brain-specific signal they can be higher."
        ),
    }


def write_report(report: dict[str, Any], output: str | Path) -> Path:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n")
    return path
