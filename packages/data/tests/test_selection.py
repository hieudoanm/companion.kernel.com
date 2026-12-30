import pandas as pd

from kernel_cognitive_aging_fm.selection import select_recordings


def frame():
    rows = []
    for task in ("resteyes", "nback"):
        for i in range(8):
            rows.append(
                {
                    "recording_id": f"{task}-{i}",
                    "task": task,
                    "participant_id": f"sub-{i}",
                    "split": "train" if i < 6 else "validation",
                    "snirf_size": 100 + i,
                    "channels_size": 10,
                }
            )
    return pd.DataFrame(rows)


def test_select_per_task_deterministic():
    a = select_recordings(frame(), tasks=["resteyes"], per_task=3, seed=7)
    b = select_recordings(frame(), tasks=["resteyes"], per_task=3, seed=7)
    assert len(a) == 3
    assert a["recording_id"].tolist() == b["recording_id"].tolist()
    assert set(a["task"]) == {"resteyes"}


def test_select_smallest():
    out = select_recordings(frame(), tasks=["nback"], per_task=2, strategy="smallest")
    assert out["snirf_size"].tolist() == [100, 101]
