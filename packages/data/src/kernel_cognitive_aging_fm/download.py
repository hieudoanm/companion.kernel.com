"""Selective, capped downloads of OpenNeuro files listed in a manifest."""

from __future__ import annotations

import os
import time
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

import pandas as pd
import requests

Kind = Literal["channels", "snirf"]


def remote_path(root: str | Path, row: pd.Series, kind: Kind) -> Path:
    """Conventional local cache path for one remote file."""
    return (
        Path(root)
        / str(row["dataset_id"])
        / str(row["dataset_version"])
        / str(row[f"{kind}_file"])
    )


def download_file(
    url: str,
    path: str | Path,
    expected_size: int | None = None,
    retries: int = 4,
    timeout: int = 60,
) -> Path:
    """Download one file with resume support and an atomic final rename."""
    path = Path(path)
    if expected_size is not None and path.exists() and path.stat().st_size == expected_size:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    for attempt in range(retries):
        try:
            start = part.stat().st_size if part.exists() else 0
            if expected_size is not None and start >= expected_size:
                break
            headers = {"Range": f"bytes={start}-"} if start else {}
            with requests.get(url, headers=headers, stream=True, timeout=timeout) as response:
                response.raise_for_status()
                mode = "ab" if start and response.status_code == 206 else "wb"
                with part.open(mode) as out:
                    for chunk in response.iter_content(chunk_size=1 << 20):
                        if chunk:
                            out.write(chunk)
            break
        except requests.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(2**attempt)
    if expected_size is not None and part.stat().st_size != expected_size:
        raise OSError(
            f"incomplete download for {path}: {part.stat().st_size} bytes, "
            f"expected {expected_size}"
        )
    os.replace(part, path)
    return path


def plan_download(
    manifest: pd.DataFrame,
    root: str | Path,
    kinds: Iterable[Kind],
) -> pd.DataFrame:
    """Return one row per file with local path, size and whether it is already complete."""
    rows = []
    for rec in manifest.itertuples(index=False):
        row = pd.Series(rec._asdict())
        for kind in kinds:
            path = remote_path(root, row, kind)
            size = int(row[f"{kind}_size"])
            rows.append(
                {
                    "recording_id": row["recording_id"],
                    "task": row["task"],
                    "kind": kind,
                    "path": str(path),
                    "url": row[f"{kind}_url"],
                    "size": size,
                    "complete": path.exists() and path.stat().st_size == size,
                }
            )
    return pd.DataFrame(rows)


def download_manifest(
    manifest: pd.DataFrame,
    root: str | Path,
    kinds: Iterable[Kind] = ("channels",),
    max_total_bytes: int = 100_000_000,
    dry_run: bool = False,
) -> dict:
    """Download selected file kinds subject to a hard total-byte cap.

    Already-complete files do not count against the cap. Nothing is downloaded with
    `dry_run=True`.
    """
    plan = plan_download(manifest, root, kinds)
    plan["needed"] = plan.apply(lambda r: 0 if r["complete"] else int(r["size"]), axis=1)
    needed = int(plan["needed"].sum())
    if needed > max_total_bytes:
        raise ValueError(
            f"selection needs {needed / 1e6:.1f} MB, above cap "
            f"{max_total_bytes / 1e6:.1f} MB; narrow the selection or raise the cap"
        )
    downloaded = []
    if not dry_run:
        for row in plan[~plan["complete"]].itertuples(index=False):
            download_file(row.url, row.path, expected_size=int(row.size))
            downloaded.append(row.path)
    return {
        "files": int(len(plan)),
        "already_complete": int(plan["complete"].sum()),
        "to_download": int((~plan["complete"]).sum()),
        "bytes_needed": needed,
        "mb_needed": round(needed / 1e6, 2),
        "downloaded": downloaded,
        "dry_run": dry_run,
    }
