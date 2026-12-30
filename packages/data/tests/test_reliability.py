import numpy as np
import pandas as pd

from kernel_cognitive_aging_fm.reliability import (
    _pairwise_summary,
    fingerprinting_report,
    select_repeated_participants,
)


def test_select_repeated_participants_requires_two_sessions():
    table = pd.DataFrame(
        {
            "participant_id": ["a", "a", "b", "c", "c", "c"],
            "task": ["resteyes"] * 6,
            "split": ["train"] * 6,
        }
    )
    chosen = select_repeated_participants(table, "resteyes", None, None, seed=0)
    assert set(chosen) == {"a", "c"}


def test_select_repeated_participants_caps_and_is_deterministic():
    table = pd.DataFrame(
        {
            "participant_id": [p for p in "abcdef" for _ in range(2)],
            "task": ["resteyes"] * 12,
            "split": ["train"] * 12,
        }
    )
    first = select_repeated_participants(table, "resteyes", None, 3, seed=1)
    second = select_repeated_participants(table, "resteyes", None, 3, seed=1)
    assert first == second
    assert len(first) == 3


def test_select_repeated_participants_split_filter():
    table = pd.DataFrame(
        {
            "participant_id": ["a", "a", "b", "b"],
            "task": ["resteyes"] * 4,
            "split": ["train", "train", "test", "test"],
        }
    )
    assert select_repeated_participants(table, "resteyes", "test", None, 0) == ["b"]


def test_pairwise_summary_per_moment():
    corrs = [
        {"sum": 0.5, "mean": 0.2, "variance": np.nan},
        {"sum": 0.7, "mean": 0.4, "variance": 0.1},
    ]
    out = _pairwise_summary(corrs)
    assert out["n_pairs"] == 2
    assert abs(out["sum"]["mean"] - 0.6) < 1e-9
    assert out["variance"]["n"] == 1


def test_fingerprinting_perfect_when_topographies_match():
    rng = np.random.default_rng(0)
    pairs = {}
    for index in range(5):
        base = rng.normal(size=(30, 2, 3))
        noise = rng.normal(scale=0.01, size=(30, 2, 3))
        pairs[f"p{index}"] = {
            "sessions": [
                {"topography": base},
                {"topography": base + noise},
            ]
        }
    report = fingerprinting_report(pairs)
    assert report["sum"]["identification_accuracy"] == 1.0
    assert report["sum"]["chance"] == 0.2


def test_mask_topography_is_binary_presence():
    from kernel_cognitive_aging_fm.reliability import mask_topography

    topo = np.array([[[1.0, np.nan], [0.0, 2.0]]])  # (1 channel, 2 wl? shape flexible)
    mask = mask_topography(topo)
    assert set(np.unique(mask)) == {0.0, 1.0}
    assert mask[0, 0, 0] == 1.0
    assert mask[0, 0, 1] == 0.0


def test_common_channel_mask_requires_finite_everywhere():
    from kernel_cognitive_aging_fm.reliability import common_channel_mask

    a = np.ones((4, 2, 3))
    b = np.ones((4, 2, 3))
    a[1] = np.nan
    b[2, 0, 0] = np.nan  # one bad entry kills the whole channel
    mask = common_channel_mask([a, b])
    assert mask.shape == (4, 1, 1)
    assert list(mask[:, 0, 0]) == [True, False, False, True]


def test_restrict_to_channels_nans_out_excluded():
    from kernel_cognitive_aging_fm.reliability import common_channel_mask, restrict_to_channels

    a = np.ones((3, 2, 3))
    b = np.ones((3, 2, 3))
    b[0] = np.nan
    mask = common_channel_mask([a, b])
    out = restrict_to_channels(a, mask)
    assert np.isnan(out[0]).all()
    assert np.isfinite(out[1:]).all()


def test_analyze_restriction_structure():
    from kernel_cognitive_aging_fm.reliability import analyze_restriction

    rng = np.random.default_rng(0)
    pairs = {}
    for index in range(4):
        base = rng.normal(size=(30, 2, 3))
        noise = rng.normal(scale=0.05, size=(30, 2, 3))
        pairs[f"p{index}"] = {
            "sessions": [{"topography": base}, {"topography": base + noise}]
        }
    mask = np.ones((30, 1, 1), dtype=bool)
    out = analyze_restriction(pairs, mask)
    assert out["n_channels"] == 30
    assert set(out) >= {
        "within_person",
        "between_person",
        "discriminability",
        "fingerprinting",
    }
    # identical-up-to-noise sessions should fingerprint perfectly
    assert out["fingerprinting"]["sum"]["identification_accuracy"] == 1.0
