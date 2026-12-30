import pandas as pd

from kernel_cognitive_aging_fm.leakage import LeakageConfig, events_for_task, run_leakage_benchmark
from kernel_cognitive_aging_fm.metadata import Metadata


def synthetic_metadata():
    recordings = []
    events = []
    for i in range(18):
        split = "train" if i < 10 else "validation" if i < 14 else "test"
        rid = f"r{i}"
        recordings.append(
            {
                "recording_id": rid,
                "task": "resteyes",
                "participant_id": f"sub-{i}",
                "session_id": "ses-3",
                "split": split,
                "age": 40,
                "sex": "female" if i % 2 else "male",
                "handedness": "right",
                "duration": 100.0,
                "sampling_rate": 4.76,
                "num_samples": 476,
                "num_channels": 1000 + i,
                "snirf_file": "x",
                "snirf_size": 1,
                "channels_file": "x",
                "channels_size": 1,
                "device_model": "Flow2.1",
                "acq_delta": "0",
                "dataset_id": "ds009191",
                "dataset_version": "1.0.1",
                "snirf_url": "x",
                "channels_url": "x",
                "channel_share": 0.5,
            }
        )
        for onset, label in [(10.0, "Open"), (40.0, "Closed"), (70.0, "Open")]:
            events.append(
                {
                    "recording_id": rid,
                    "onset": onset,
                    "duration": 20.0,
                    "trial_type": label,
                }
            )
    return Metadata(
        recordings=pd.DataFrame(recordings),
        events=pd.DataFrame(events),
        participants=pd.DataFrame(),
        channels=pd.DataFrame(),
    )


def test_events_for_task_excludes_rest():
    metadata = synthetic_metadata()
    rest = metadata.events.iloc[:1].copy()
    rest["trial_type"] = "Rest"
    metadata = Metadata(
        recordings=metadata.recordings,
        events=pd.concat([metadata.events, rest]),
        participants=metadata.participants,
        channels=metadata.channels,
    )
    frame = events_for_task(metadata, "resteyes")
    assert not frame["trial_type"].str.startswith("Rest").any()
    assert {"onset_fraction", "midpoint_fraction"} <= set(frame.columns)


def test_leakage_benchmark_runs():
    result = run_leakage_benchmark(
        synthetic_metadata(), LeakageConfig(task="resteyes", max_iter=200)
    )
    assert result["source_events"] == 54
    assert result["windows"] == 108
    assert result["classes"] == ["Closed", "Open"]
    assert set(result["baselines"]) >= {
        "majority",
        "time_only_linear",
        "time_only_tree",
        "time_plus_session_device_tree",
        "recording_quality",
    }
    assert "balanced_accuracy" in result["baselines"]["time_only_tree"]["test"]
