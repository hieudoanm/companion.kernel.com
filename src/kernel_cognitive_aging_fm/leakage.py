"""Leakage-aware control baselines for block-condition decoding.

These baselines intentionally use no brain signals. They measure how much condition information
is available from protocol timing, recording metadata, and channel-missingness patterns.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

from kernel_cognitive_aging_fm.metadata import Metadata

TIME_COLUMNS = [
    "window_start",
    "window_midpoint",
    "window_start_fraction",
    "window_midpoint_fraction",
]
QUALITY_COLUMNS = ["duration_recording", "sampling_rate", "num_channels", "channel_share"]
CONTEXT_COLUMNS = ["session_id", "device_model"]
SPLITS = ("train", "validation", "test")


@dataclass(frozen=True)
class LeakageConfig:
    task: str
    include_rest: bool = False
    max_iter: int = 2000
    window_seconds: float = 10.0
    window_stride: float | None = None
    skip: float = 0.0


def events_for_task(
    metadata: Metadata,
    task: str,
    include_rest: bool = False,
) -> pd.DataFrame:
    """Join block events with recording metadata for one task."""
    if task not in set(metadata.recordings["task"]):
        present = sorted(metadata.recordings["task"].unique())
        raise ValueError(f"unknown task {task!r}; available tasks are {present}")
    frame = metadata.events.merge(
        metadata.recordings,
        on="recording_id",
        how="inner",
        suffixes=("_event", "_recording"),
    )
    # The published events table also carries split. The recording table is canonical, but
    # verify that the two annotators agree rather than silently discarding one of them.
    if "split_event" in frame or "split_recording" in frame:
        if "split_event" in frame and "split_recording" in frame:
            mismatch = frame["split_event"] != frame["split_recording"]
            if mismatch.any():
                n = int(mismatch.sum())
                raise ValueError(f"events/recordings split mismatch in {n} rows")
        frame["split"] = frame.get("split_recording", frame.get("split_event"))
    frame = frame[frame["task"] == task].copy()
    if not include_rest:
        frame = frame[~frame["trial_type"].str.startswith("Rest")].copy()
    if frame.empty:
        raise ValueError(f"no non-rest events remain for task {task!r}")
    frame["midpoint"] = frame["onset"] + frame["duration_event"] / 2
    frame["onset_fraction"] = frame["onset"] / frame["duration_recording"]
    frame["midpoint_fraction"] = frame["midpoint"] / frame["duration_recording"]
    return frame.reset_index(drop=True)


def windows_for_task(
    metadata: Metadata,
    task: str,
    include_rest: bool = False,
    seconds: float = 10.0,
    stride: float | None = None,
    skip: float = 0.0,
) -> pd.DataFrame:
    """Expand task blocks into fixed-length windows without reading any signals.

    This mirrors the timing structure of signal-window decoding while remaining metadata-only.
    Window-level time controls use the absolute start/midpoint within the recording, not the
    block duration. Block duration is a protocol/performance shortcut rather than a feature a
    fixed-length signal window would ordinarily expose.
    """
    if seconds <= 0:
        raise ValueError("seconds must be positive")
    stride = seconds if stride is None else stride
    if stride <= 0:
        raise ValueError("stride must be positive")
    blocks = events_for_task(metadata, task, include_rest=include_rest)
    indices: list[int] = []
    starts: list[float] = []
    for pos, block in enumerate(blocks.itertuples(index=False)):
        onset = float(block.onset)
        block_end = min(onset + float(block.duration_event), float(block.duration_recording))
        first = onset + skip
        final = block_end - seconds
        if final < first:
            continue
        count = int(np.floor((final - first) / stride + 1e-9)) + 1
        for k in range(count):
            start = first + k * stride
            if start >= -1e-9 and start + seconds <= float(block.duration_recording) + 1e-9:
                indices.append(pos)
                starts.append(max(0.0, start))
    if not indices:
        raise ValueError(f"no {seconds}-second windows fit inside selected blocks")
    out = blocks.iloc[indices].copy().reset_index(drop=True)
    out["window_start"] = starts
    out["window_end"] = out["window_start"] + seconds
    out["window_midpoint"] = out["window_start"] + seconds / 2
    out["window_start_fraction"] = out["window_start"] / out["duration_recording"]
    out["window_midpoint_fraction"] = out["window_midpoint"] / out["duration_recording"]
    return out


def evaluation_frame(metadata: Metadata, config: LeakageConfig) -> pd.DataFrame:
    """The exact row frame used by a leakage benchmark, useful for aligning external features."""
    return windows_for_task(
        metadata,
        config.task,
        include_rest=config.include_rest,
        seconds=config.window_seconds,
        stride=config.window_stride,
        skip=config.skip,
    )


def _split_arrays(frame: pd.DataFrame, columns: list[str]):
    return {
        split: frame.loc[frame["split"] == split, columns]
        for split in SPLITS
        if (frame["split"] == split).any()
    }


def _labels(frame: pd.DataFrame):
    return {
        split: frame.loc[frame["split"] == split, "trial_type"].to_numpy()
        for split in SPLITS
        if (frame["split"] == split).any()
    }


def _metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
    }


def _eval_predictions(model: Any, x: dict[str, Any], y: dict[str, np.ndarray]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for split in x:
        if split == "train":
            continue
        pred = model.predict(x[split])
        out[split] = _metrics(y[split], pred) | {"n": int(len(y[split]))}
    return out


def _tabular_model(
    numeric_columns: list[str],
    categorical_columns: list[str],
    max_iter: int,
    estimator: str = "logistic",
):
    transformers = [("numeric", StandardScaler(), numeric_columns)]
    if categorical_columns:
        transformers.append(
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_columns,
            )
        )
    if estimator == "logistic":
        classifier = LogisticRegression(max_iter=max_iter, class_weight="balanced")
    elif estimator == "tree":
        # A deep tree can represent alternating block-order patterns that a linear model cannot.
        # This is intentional: the control estimates how much protocol timing alone can leak.
        classifier = DecisionTreeClassifier(class_weight="balanced", random_state=0)
    else:
        raise ValueError("estimator must be 'logistic' or 'tree'")
    return Pipeline(
        [
            ("features", ColumnTransformer(transformers, sparse_threshold=0.3)),
            ("classifier", classifier),
        ]
    )


def evaluate_tabular_baseline(
    frame: pd.DataFrame,
    numeric_columns: list[str],
    categorical_columns: list[str] | None = None,
    max_iter: int = 2000,
    estimator: str = "logistic",
) -> dict[str, Any]:
    """Fit on train and evaluate validation/test for a tabular control."""
    categorical_columns = categorical_columns or []
    columns = numeric_columns + categorical_columns
    x = _split_arrays(frame, columns)
    y = _labels(frame)
    if len(np.unique(y["train"])) < 2:
        raise ValueError("train split has fewer than two classes")
    model = _tabular_model(numeric_columns, categorical_columns, max_iter, estimator)
    model.fit(x["train"], y["train"])
    return _eval_predictions(model, x, y)


def evaluate_sparse_baseline(
    x_all: sparse.csr_matrix,
    frame: pd.DataFrame,
    max_iter: int = 2000,
) -> dict[str, Any]:
    """Fit/evaluate a sparse control such as the channel-missingness matrix."""
    split_index = {
        split: np.flatnonzero(frame["split"].to_numpy() == split)
        for split in SPLITS
        if (frame["split"] == split).any()
    }
    x = {split: x_all[index] for split, index in split_index.items()}
    y = _labels(frame)
    model = LogisticRegression(max_iter=max_iter, class_weight="balanced")
    model.fit(x["train"], y["train"])
    return _eval_predictions(model, x, y)


def majority_baseline(frame: pd.DataFrame) -> dict[str, Any]:
    y = _labels(frame)
    train_n = int((frame["split"] == "train").sum())
    model = DummyClassifier(strategy="most_frequent")
    model.fit(np.zeros((train_n, 1)), y["train"])
    out = {}
    for split in ("validation", "test"):
        if split not in y:
            continue
        pred = model.predict(np.zeros((len(y[split]), 1)))
        out[split] = _metrics(y[split], pred) | {"n": int(len(y[split]))}
    return out


def class_counts(frame: pd.DataFrame) -> dict[str, dict[str, int]]:
    return {
        split: {
            str(k): int(v)
            for k, v in frame.loc[frame["split"] == split, "trial_type"]
            .value_counts()
            .sort_index()
            .items()
        }
        for split in SPLITS
        if (frame["split"] == split).any()
    }


def run_leakage_benchmark(
    metadata: Metadata,
    config: LeakageConfig,
    missingness: sparse.csr_matrix | None = None,
) -> dict[str, Any]:
    """Run every metadata-only control for one task."""
    frame = evaluation_frame(metadata, config)
    baselines: dict[str, Any] = {
        "majority": majority_baseline(frame),
        "time_only_linear": evaluate_tabular_baseline(
            frame, TIME_COLUMNS, max_iter=config.max_iter
        ),
        "time_only_tree": evaluate_tabular_baseline(
            frame, TIME_COLUMNS, max_iter=config.max_iter, estimator="tree"
        ),
        "time_plus_session_device_tree": evaluate_tabular_baseline(
            frame,
            TIME_COLUMNS,
            categorical_columns=CONTEXT_COLUMNS,
            max_iter=config.max_iter,
            estimator="tree",
        ),
        "recording_quality": evaluate_tabular_baseline(
            frame,
            QUALITY_COLUMNS,
            categorical_columns=CONTEXT_COLUMNS,
            max_iter=config.max_iter,
        ),
    }
    if missingness is not None:
        if len(missingness.shape) != 2 or missingness.shape[0] != len(frame):
            raise ValueError(
                f"missingness rows {missingness.shape} do not match events {len(frame)}"
            )
        baselines["missingness_mask"] = evaluate_sparse_baseline(
            missingness, frame, max_iter=config.max_iter
        )
    return {
        "task": config.task,
        "include_rest": config.include_rest,
        "windows": int(len(frame)),
        "source_events": int(
            frame[["recording_id", "onset", "duration_event", "trial_type"]]
            .drop_duplicates()
            .shape[0]
        ),
        "window_seconds": config.window_seconds,
        "window_stride": config.window_stride or config.window_seconds,
        "skip": config.skip,
        "recordings": int(frame["recording_id"].nunique()),
        "participants": int(frame["participant_id"].nunique()),
        "classes": sorted(map(str, frame["trial_type"].unique())),
        "class_counts": class_counts(frame),
        "baselines": baselines,
        "interpretation": {
            "time_only_linear": (
                "Linear control for monotonic drift. It is a weak lower bound, not the primary "
                "block-order control."
            ),
            "time_only_tree": (
                "Nonlinear control for fixed or alternating block order. A signal model should "
                "beat this before claiming neural decoding."
            ),
            "time_plus_session_device_tree": (
                "Stronger nonlinear protocol-confound control adding visit number and headset."
            ),
            "recording_quality": (
                "Control for metadata shortcuts including duration, channel count, channel share "
                "and sampling rate."
            ),
            "missingness_mask": (
                "Optional control using which source-detector pairs survived quality checks."
            ),
        },
    }
