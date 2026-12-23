"""Small metadata tables for the Kernel Cognitive Aging dataset.

The Hugging Face repository contains only metadata and download links. Downloading every table
is a few MB, unlike the roughly 265 GB of SNIRF signals on OpenNeuro.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import requests

HF_DATASET = "KernelCo/cognitive-aging"
# Pin the metadata revision for reproducibility. Override when deliberately updating.
HF_REVISION = "b55fbdcbffc7705f3f2b5b2c32203c41f995fe65"
SPLITS = ("train", "validation", "test")


def hf_url(path: str, revision: str = HF_REVISION) -> str:
    return (
        f"https://huggingface.co/datasets/{HF_DATASET}/resolve/{revision}/{path}"
    )


def table_paths() -> dict[str, str]:
    paths = {"channels": "channels.parquet"}
    for table in ("recordings", "events", "participants"):
        for split in SPLITS:
            paths[f"{table}_{split}"] = f"{table}/{split}.parquet"
    return paths


def download_file(
    url: str,
    path: Path,
    refresh: bool = False,
    timeout: int = 120,
    retries: int = 4,
) -> Path:
    """Download one small metadata file atomically, retrying transient CDN timeouts."""
    if path.exists() and not refresh:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    for attempt in range(retries):
        try:
            with requests.get(url, stream=True, timeout=timeout) as response:
                response.raise_for_status()
                with part.open("wb") as out:
                    for chunk in response.iter_content(chunk_size=1 << 20):
                        if chunk:
                            out.write(chunk)
            part.replace(path)
            return path
        except requests.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(2**attempt)
    raise AssertionError("unreachable")


def download_metadata(
    cache_dir: str | Path = "data/metadata",
    revision: str = HF_REVISION,
    refresh: bool = False,
) -> dict[str, Path]:
    """Download all metadata tables, returning local paths keyed by table/split name."""
    root = Path(cache_dir) / revision
    return {
        name: download_file(hf_url(path, revision), root / path, refresh=refresh)
        for name, path in table_paths().items()
    }


@dataclass(frozen=True)
class Metadata:
    recordings: pd.DataFrame
    events: pd.DataFrame
    participants: pd.DataFrame
    channels: pd.DataFrame
    revision: str = HF_REVISION


def _read_split_table(paths: dict[str, Path], table: str) -> pd.DataFrame:
    frames = []
    for split in SPLITS:
        frame = pd.read_parquet(paths[f"{table}_{split}"])
        if "split" not in frame:
            frame["split"] = split
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def load_metadata(
    cache_dir: str | Path = "data/metadata",
    revision: str = HF_REVISION,
    refresh: bool = False,
) -> Metadata:
    """Load recordings, events, participants and channels without downloading signals."""
    paths = download_metadata(cache_dir, revision=revision, refresh=refresh)
    return Metadata(
        recordings=_read_split_table(paths, "recordings"),
        events=_read_split_table(paths, "events"),
        participants=_read_split_table(paths, "participants"),
        channels=pd.read_parquet(paths["channels"]),
        revision=revision,
    )


def task_summary(recordings: pd.DataFrame) -> pd.DataFrame:
    """Per-task recording, participant, hour and compressed-file-size summary."""
    out = recordings.groupby("task").agg(
        recordings=("recording_id", "size"),
        participants=("participant_id", "nunique"),
        hours=("duration", lambda x: x.sum() / 3600),
        signal_gb=("snirf_size", lambda x: x.sum() / 1e9),
        channel_tsv_mb=("channels_size", lambda x: x.sum() / 1e6),
    )
    return out.sort_values("recordings", ascending=False).round(
        {"hours": 2, "signal_gb": 2, "channel_tsv_mb": 1}
    )
