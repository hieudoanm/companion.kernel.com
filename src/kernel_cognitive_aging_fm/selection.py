"""Select small, explicit subsets of recordings without downloading the full dataset."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

import pandas as pd


def _stable_offset(text: str) -> int:
    return sum((i + 1) * ord(ch) for i, ch in enumerate(text))


def select_recordings(
    recordings: pd.DataFrame,
    tasks: Sequence[str] | None = None,
    splits: Sequence[str] | None = None,
    per_task: int | None = None,
    strategy: str = "random",
    seed: int = 0,
    max_snirf_bytes: int | None = None,
) -> pd.DataFrame:
    """Select recordings by task/split.

    `strategy="random"` is deterministic for a fixed seed. `strategy="smallest"` is useful for
    smoke tests because it chooses the smallest SNIRF files, but it is scientifically biased and
    should not be used for final benchmark results.
    """
    if strategy not in {"random", "smallest"}:
        raise ValueError("strategy must be 'random' or 'smallest'")
    out = recordings.copy()
    if tasks:
        unknown = sorted(set(tasks) - set(out["task"]))
        if unknown:
            raise ValueError(f"unknown task(s): {unknown}")
        out = out[out["task"].isin(tasks)]
    if splits:
        unknown = sorted(set(splits) - set(out["split"]))
        if unknown:
            raise ValueError(f"unknown split(s): {unknown}")
        out = out[out["split"].isin(splits)]
    if max_snirf_bytes is not None:
        out = out[out["snirf_size"] <= max_snirf_bytes]
    if per_task is None:
        return out.sort_values(["task", "recording_id"]).reset_index(drop=True)

    chosen = []
    for task, group in out.groupby("task", sort=True):
        n = min(per_task, len(group))
        if strategy == "smallest":
            piece = group.nsmallest(n, "snirf_size")
        else:
            piece = group.sample(n=n, random_state=seed + _stable_offset(task))
        chosen.append(piece)
    if not chosen:
        return out.iloc[0:0].reset_index(drop=True)
    return pd.concat(chosen).sort_values(["task", "recording_id"]).reset_index(drop=True)


def write_manifest(frame: pd.DataFrame, output: str | Path) -> Path:
    """Write a selection manifest as CSV or JSON, preserving all metadata columns."""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    out = frame.copy()
    out["estimated_download_bytes"] = out["snirf_size"] + out["channels_size"]
    if path.suffix.lower() == ".json":
        payload = json.dumps(out.to_dict(orient="records"), indent=2)
        path.write_text(payload + "\n")
    elif path.suffix.lower() == ".csv":
        out.to_csv(path, index=False)
    else:
        raise ValueError("manifest output must end in .csv or .json")
    return path


def read_manifest(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if path.suffix.lower() == ".json":
        return pd.DataFrame(json.loads(path.read_text()))
    if path.suffix.lower() == ".csv":
        return pd.read_csv(path)
    raise ValueError("manifest must end in .csv or .json")
