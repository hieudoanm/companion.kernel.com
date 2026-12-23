import numpy as np
import pandas as pd

from kernel_cognitive_aging_fm.features import (
    block_responses,
    contrast_topography,
    correlation_per_moment,
    preprocess_moments,
)


def _synthetic(seed=0, times=100, channels=8):
    rng = np.random.default_rng(seed)
    time = np.arange(times) / 5.0
    data = rng.normal(size=(times, channels, 2, 3))
    data[:, :, :, 0] = np.exp(data[:, :, :, 0] * 0.1 + 10)  # positive photon counts
    return time, data


def test_preprocess_zscores_each_channel_and_moment():
    time, data = _synthetic()
    out = preprocess_moments(data)
    assert out.shape == data.shape
    assert np.allclose(np.nanmean(out, axis=0), 0, atol=1e-9)
    assert np.allclose(np.nanstd(out, axis=0), 1, atol=1e-9)


def test_preprocess_preserves_nans():
    time, data = _synthetic()
    data[:, 0, :, :] = np.nan
    out = preprocess_moments(data)
    assert np.isnan(out[:, 0, :, :]).all()
    assert np.isfinite(out[:, 1, :, :]).all()


def test_block_responses_skip_excludes_early_seconds():
    times = 200
    time = np.arange(times) / 5.0  # 5 Hz, 40 s
    data = np.zeros((times, 4, 2, 3))
    # constant 1.0 everywhere; 2.0 during the first 5 s of the block
    data[:] = 1.0
    data[10:25] = 2.0  # seconds 2.0..4.8, entirely inside the skipped first 5 s of the block
    events = pd.DataFrame(
        {"onset": [0.0], "duration": [20.0], "trial_type": ["Open"]}
    )
    resp = block_responses(data, time, events, ["Open"], skip=5.0)
    # after skipping 5 s, only the constant part remains inside the block
    assert np.allclose(resp["Open"], 1.0)
    resp0 = block_responses(data, time, events, ["Open"], skip=0.0)
    assert resp0["Open"].mean() > 1.0


def test_block_responses_missing_condition_is_nan():
    time, data = _synthetic()
    events = pd.DataFrame({"onset": [0.0], "duration": [5.0], "trial_type": ["Open"]})
    resp = block_responses(data, time, events, ["Open", "Closed"])
    assert np.isnan(resp["Closed"]).all()


def test_correlation_per_moment_identical_is_one():
    rng = np.random.default_rng(0)
    topo = rng.normal(size=(20, 2, 3))
    corr = correlation_per_moment(topo, topo.copy(), min_channels=5)
    assert all(np.isfinite(v) for v in corr.values())
    assert all(abs(v - 1.0) < 1e-9 for v in corr.values())


def test_correlation_per_moment_requires_shared_finite():
    rng = np.random.default_rng(0)
    a = rng.normal(size=(20, 2, 3))
    b = rng.normal(size=(20, 2, 3))
    a[:19] = np.nan  # leave only one finite channel row -> below min_channels
    b[:19] = np.nan
    corr = correlation_per_moment(a, b, min_channels=5)
    assert all(np.isnan(v) for v in corr.values())


def test_contrast_is_difference():
    rng = np.random.default_rng(0)
    ra = rng.normal(size=(5, 2, 3))
    rb = rng.normal(size=(5, 2, 3))
    topo = contrast_topography({"A": ra, "B": rb}, "A", "B")
    assert np.allclose(topo, ra - rb)
