"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from kernel_cognitive_aging_fm.channels import missingness_matrix_for_events
from kernel_cognitive_aging_fm.download import download_manifest
from kernel_cognitive_aging_fm.leakage import (
    LeakageConfig,
    evaluation_frame,
    run_leakage_benchmark,
)
from kernel_cognitive_aging_fm.metadata import load_metadata, task_summary
from kernel_cognitive_aging_fm.selection import read_manifest, select_recordings, write_manifest


def _json_dump(payload: dict, output: str | Path | None) -> None:
    text = json.dumps(payload, indent=2)
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n")
        print(path)
    else:
        print(text)


def _metadata(args):
    return load_metadata(cache_dir=args.cache_dir, revision=args.revision, refresh=args.refresh)


def cmd_summary(args) -> int:
    metadata = _metadata(args)
    summary = task_summary(metadata.recordings)
    if args.json:
        payload = {
            "metadata_revision": metadata.revision,
            "participants": int(metadata.recordings["participant_id"].nunique()),
            "recordings": int(len(metadata.recordings)),
            "hours": round(float(metadata.recordings["duration"].sum() / 3600), 2),
            "remote_signal_gb": round(float(metadata.recordings["snirf_size"].sum() / 1e9), 2),
            "tasks": summary.reset_index().to_dict(orient="records"),
        }
        _json_dump(payload, args.output)
    else:
        print(f"metadata revision: {metadata.revision}")
        print(f"participants: {metadata.recordings['participant_id'].nunique()}")
        print(f"recordings: {len(metadata.recordings)}")
        print(f"hours: {metadata.recordings['duration'].sum() / 3600:.1f}")
        print(f"remote signals: {metadata.recordings['snirf_size'].sum() / 1e9:.1f} GB")
        print()
        print(summary.to_string())
    return 0


def cmd_select(args) -> int:
    metadata = _metadata(args)
    selection = select_recordings(
        metadata.recordings,
        tasks=args.task,
        splits=args.split,
        per_task=args.per_task,
        strategy=args.strategy,
        seed=args.seed,
        max_snirf_bytes=int(args.max_file_mb * 1e6) if args.max_file_mb else None,
    )
    path = write_manifest(selection, args.output)
    payload = {
        "manifest": str(path),
        "recordings": int(len(selection)),
        "participants": int(selection["participant_id"].nunique()),
        "signal_mb": round(float(selection["snirf_size"].sum() / 1e6), 1),
        "channels_mb": round(float(selection["channels_size"].sum() / 1e6), 1),
        "tasks": sorted(selection["task"].unique().tolist()),
    }
    print(json.dumps(payload, indent=2))
    return 0


def cmd_download(args) -> int:
    manifest = read_manifest(args.manifest)
    report = download_manifest(
        manifest,
        args.root,
        kinds=args.kind,
        max_total_bytes=int(args.max_mb * 1e6),
        dry_run=args.dry_run,
    )
    print(json.dumps(report, indent=2))
    return 0


def _download_task_channels(metadata, task: str, root: str | Path, max_mb: float) -> dict:
    rows = metadata.recordings[metadata.recordings["task"] == task].copy()
    return download_manifest(
        rows,
        root,
        kinds=("channels",),
        max_total_bytes=int(max_mb * 1e6),
        dry_run=False,
    )


def cmd_leakage(args) -> int:
    metadata = _metadata(args)
    missingness = None
    mask_report = None
    config = LeakageConfig(
        task=args.task,
        include_rest=args.include_rest,
        max_iter=args.max_iter,
        window_seconds=args.window_seconds,
        window_stride=args.stride,
        skip=args.skip,
    )
    if args.with_mask:
        mask_report = _download_task_channels(
            metadata, args.task, args.data_root, args.max_channels_mb
        )
        events = evaluation_frame(metadata, config)
        missingness, vocabulary = missingness_matrix_for_events(
            events, metadata.recordings, args.data_root
        )
        mask_report["features"] = len(vocabulary)
    result = run_leakage_benchmark(metadata, config, missingness=missingness)
    result["metadata_revision"] = metadata.revision
    if mask_report is not None:
        result["missingness_download"] = mask_report
    result["caveats"] = [
        "These are controls, not neural decoding results.",
        "Use the predefined participant-wise splits; do not randomly split windows.",
        (
            "Channel names are namespaced by headset because names are not comparable "
            "across generations."
        ),
    ]
    _json_dump(result, args.output)
    return 0


def cmd_plan_windows(args) -> int:
    from kernel_cognitive_aging_fm.signals import plan_windows

    events = args.event if args.event else None
    payload = plan_windows(
        task=args.task,
        split=args.split,
        seconds=args.seconds,
        stride=args.stride,
        events=events,
        channels=args.channels,
        cache_dir=args.kernel_cache,
        skip=args.skip,
        normalize=args.normalize,
        per_block=args.per_block,
    )
    _json_dump(payload, args.output)
    return 0


def cmd_reliability(args) -> int:
    from kernel_cognitive_aging_fm.reliability import run_reliability, write_report

    report = run_reliability(
        task=args.task,
        condition_a=args.condition_a,
        condition_b=args.condition_b,
        split=args.split,
        max_participants=args.max_participants,
        seed=args.seed,
        skip=args.skip,
        cache_dir=args.kernel_cache,
        topo_cache_dir=args.topo_cache,
        short_max_mm=args.short_max_mm,
        long_min_mm=args.long_min_mm,
    )
    if args.output:
        path = write_report(report, args.output)
        print(path)
    else:
        print(json.dumps(report, indent=2))
    return 0


def add_metadata_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--cache-dir", default="data/metadata")
    parser.add_argument("--revision", default=None)
    parser.add_argument("--refresh", action="store_true")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kca-fm",
        description=(
            "Leakage-aware benchmarking and selective TD-fNIRS data handling for "
            "Kernel Cognitive Aging"
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    summary = sub.add_parser("summary", help="download small metadata tables and summarize tasks")
    add_metadata_args(summary)
    summary.add_argument("--json", action="store_true")
    summary.add_argument("--output")
    summary.set_defaults(func=cmd_summary)

    select = sub.add_parser("select", help="write a small recording-selection manifest")
    add_metadata_args(select)
    select.add_argument("--task", action="append", help="task to include; repeatable")
    select.add_argument("--split", action="append", help="split to include; repeatable")
    select.add_argument("--per-task", type=int)
    select.add_argument("--strategy", choices=["random", "smallest"], default="random")
    select.add_argument("--seed", type=int, default=0)
    select.add_argument("--max-file-mb", type=float)
    select.add_argument("--output", required=True)
    select.set_defaults(func=cmd_select)

    download = sub.add_parser("download", help="selectively download files in a manifest")
    download.add_argument("manifest")
    download.add_argument("--root", default="data/openneuro")
    download.add_argument(
        "--kind",
        action="append",
        choices=["channels", "snirf"],
        default=["channels"],
        help="file kind; repeat for both. Default: channels",
    )
    download.add_argument("--max-mb", type=float, default=100.0)
    download.add_argument("--dry-run", action="store_true")
    download.set_defaults(func=cmd_download)

    leakage = sub.add_parser("leakage", help="run no-signal leakage/control baselines")
    add_metadata_args(leakage)
    leakage.add_argument("--task", required=True)
    leakage.add_argument("--include-rest", action="store_true")
    leakage.add_argument("--with-mask", action="store_true")
    leakage.add_argument("--data-root", default="data/openneuro")
    leakage.add_argument("--max-channels-mb", type=float, default=250.0)
    leakage.add_argument("--max-iter", type=int, default=2000)
    leakage.add_argument("--window-seconds", type=float, default=10.0)
    leakage.add_argument("--stride", type=float)
    leakage.add_argument("--skip", type=float, default=0.0)
    leakage.add_argument("--output")
    leakage.set_defaults(func=cmd_leakage)

    plan = sub.add_parser(
        "plan-windows",
        help="estimate window counts/cache size without downloading SNIRF signals",
    )
    plan.add_argument("--task", action="append", required=True)
    plan.add_argument("--split", action="append")
    plan.add_argument("--seconds", type=float, default=16.0)
    plan.add_argument("--stride", type=float)
    plan.add_argument("--event", action="append")
    plan.add_argument("--channels", choices=["shared", "all"], default="shared")
    plan.add_argument("--kernel-cache", default="data/kernel-cache")
    plan.add_argument("--skip", type=float, default=0.0)
    plan.add_argument("--normalize", choices=["recording"])
    plan.add_argument("--per-block", action="store_true")
    plan.add_argument("--output")
    plan.set_defaults(func=cmd_plan_windows)

    reliability = sub.add_parser(
        "reliability",
        help=(
            "test-retest reliability of condition-contrast topographies across repeated "
            "sessions; downloads SNIRF files only for the selected participants"
        ),
    )
    reliability.add_argument("--task", default="resteyes")
    reliability.add_argument("--condition-a", default="Open")
    reliability.add_argument("--condition-b", default="Closed")
    reliability.add_argument("--split", default=None)
    reliability.add_argument("--max-participants", type=int, default=15)
    reliability.add_argument("--seed", type=int, default=0)
    reliability.add_argument("--skip", type=float, default=5.0)
    reliability.add_argument("--short-max-mm", type=float, default=15.0)
    reliability.add_argument("--long-min-mm", type=float, default=30.0)
    reliability.add_argument("--kernel-cache", default="data/kernel-cache")
    reliability.add_argument("--topo-cache", default="data/topo-cache")
    reliability.add_argument("--output")
    reliability.set_defaults(func=cmd_reliability)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "revision", None) is None and hasattr(args, "revision"):
        # None means metadata.py's pinned default through load_metadata's signature.
        from kernel_cognitive_aging_fm.metadata import HF_REVISION

        args.revision = HF_REVISION
    try:
        return int(args.func(args))
    except (ValueError, FileNotFoundError, ImportError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
