import pandas as pd

from kernel_cognitive_aging_fm.download import plan_download


def test_plan_download(tmp_path):
    manifest = pd.DataFrame(
        {
            "recording_id": ["r1"],
            "task": ["resteyes"],
            "dataset_id": ["ds009191"],
            "dataset_version": ["1.0.1"],
            "channels_file": ["sub-a/channels.tsv"],
            "channels_size": [12],
            "channels_url": ["https://example.invalid/channels"],
            "snirf_file": ["sub-a/data.snirf"],
            "snirf_size": [99],
            "snirf_url": ["https://example.invalid/snirf"],
        }
    )
    plan = plan_download(manifest, tmp_path, ("channels", "snirf"))
    assert len(plan) == 2
    assert set(plan["kind"]) == {"channels", "snirf"}
    assert plan["size"].sum() == 111
    assert not plan["complete"].any()
