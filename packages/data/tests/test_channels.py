import pandas as pd

from kernel_cognitive_aging_fm.channels import (
    missingness_matrix_for_events,
    parse_channel_name,
    read_pair_names,
)


def test_parse_channel_name():
    assert parse_channel_name("M000S00-M000D00-690.0-sum") == (
        "M000S00-M000D00",
        690.0,
        "sum",
    )


def test_missingness_matrix(tmp_path):
    rel = "sub-a/ses-1/nirs/sub-a_ses-1_task-resteyes_channels.tsv"
    path = tmp_path / "ds009191" / "1.0.1" / rel
    path.parent.mkdir(parents=True)
    path.write_text(
        "name\ttype\tsource\tdetector\twavelength_nominal\tunits\n"
        "S1-D1-690.0-sum\tMISC\tS1\tD1\t690.0\tn/a\n"
        "S1-D1-905.0-mean\tMISC\tS1\tD1\t905.0\tps\n"
        "S1-D2-690.0-sum\tMISC\tS1\tD2\t690.0\tn/a\n"
    )
    recordings = pd.DataFrame(
        {
            "recording_id": ["r1"],
            "dataset_id": ["ds009191"],
            "dataset_version": ["1.0.1"],
            "channels_file": [rel],
            "channels_size": [path.stat().st_size],
            "device_model": ["Flow2.1"],
        }
    )
    events = pd.DataFrame({"recording_id": ["r1", "r1"], "trial_type": ["Open", "Closed"]})
    matrix, vocab = missingness_matrix_for_events(events, recordings, tmp_path)
    assert matrix.shape == (2, 2)
    assert matrix.nnz == 4
    assert vocab == ["Flow2.1::S1-D1", "Flow2.1::S1-D2"]
    assert read_pair_names(path) == {"S1-D1", "S1-D2"}
