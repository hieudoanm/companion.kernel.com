"""Utilities for channel layout files and missing-channel patterns."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from kernel_cognitive_aging_fm.download import remote_path

MOMENTS = ("sum", "mean", "variance")


def parse_channel_name(name: str) -> tuple[str, float, str]:
    """Parse names such as `M000S00-M000D00-690.0-sum`.

    Returns `(source-detector pair, wavelength nm, moment)`. Channel names are meaningful within
    one headset generation, but not across generations.
    """
    pair, wavelength, moment = name.rsplit("-", 2)
    if moment not in MOMENTS:
        raise ValueError(f"unexpected channel name {name!r}")
    return pair, float(wavelength), moment


def read_pair_names(path: str | Path) -> set[str]:
    """Read the source-detector pairs present in one recording's channels.tsv."""
    frame = pd.read_csv(path, sep="\t", usecols=["name"])
    return {parse_channel_name(name)[0] for name in frame["name"]}


def pair_vocabulary(
    pair_sets: dict[str, set[str]], device_by_recording: dict[str, str]
) -> list[str]:
    """Union vocabulary, namespaced by headset generation to avoid false alignment."""
    values = set()
    for recording_id, pairs in pair_sets.items():
        device = device_by_recording[recording_id]
        values.update(f"{device}::{pair}" for pair in pairs)
    return sorted(values)


def missingness_matrix_for_recordings(
    recording_ids: list[str],
    recordings: pd.DataFrame,
    data_root: str | Path,
) -> tuple[sparse.csr_matrix, list[str], dict[str, int]]:
    """Build a sparse observed-pair matrix for unique recordings.

    Each feature is `device_model::source-detector`. A value of one means that at least one
    wavelength/moment row for that pair survived Kernel's quality checks in the channels.tsv.
    Files must already exist under `data_root`; use the download command first.
    """
    info = recordings.set_index("recording_id")
    pair_sets: dict[str, set[str]] = {}
    missing_files: dict[str, int] = {}
    for recording_id in recording_ids:
        row = info.loc[recording_id]
        path = remote_path(data_root, row, "channels")
        if not path.exists():
            missing_files[recording_id] = int(row["channels_size"])
            continue
        pair_sets[recording_id] = read_pair_names(path)
    if missing_files:
        examples = ", ".join(list(missing_files)[:3])
        raise FileNotFoundError(
            f"channels.tsv missing for {len(missing_files)} recordings ({examples}...); "
            "run the download command for those recordings first"
        )

    device_by_recording = info.loc[recording_ids, "device_model"].to_dict()
    vocab = pair_vocabulary(pair_sets, device_by_recording)
    index = {name: i for i, name in enumerate(vocab)}
    matrix = sparse.lil_matrix((len(recording_ids), len(vocab)), dtype=np.float32)
    for row_i, recording_id in enumerate(recording_ids):
        device = device_by_recording[recording_id]
        for pair in pair_sets[recording_id]:
            matrix[row_i, index[f"{device}::{pair}"]] = 1.0
    return matrix.tocsr(), vocab, device_by_recording


def missingness_matrix_for_events(
    events: pd.DataFrame,
    recordings: pd.DataFrame,
    data_root: str | Path,
) -> tuple[sparse.csr_matrix, list[str]]:
    """Build event-aligned missingness features.

    Every event in one recording receives that recording's identical pair-presence vector. That
    is intentional: this control measures how much condition information is available from the
    recording-level missingness pattern alone.
    """
    unique_ids = list(pd.unique(events["recording_id"]))
    base, vocab, _ = missingness_matrix_for_recordings(unique_ids, recordings, data_root)
    row_lookup = {recording_id: i for i, recording_id in enumerate(unique_ids)}
    event_rows = events["recording_id"].map(row_lookup).to_numpy()
    return base[event_rows].tocsr(), vocab
