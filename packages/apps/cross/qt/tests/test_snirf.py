"""Standards-oriented SNIRF export tests."""

import h5py
import numpy as np

from kernel_companion.core.model import TelemetryEvent
from kernel_companion.core.snirf import MOMENT_DATATYPE, validate_snirf_structure, write_snirf
from kernel_companion.core.stream import SyntheticKernelStream


def test_write_snirf_contains_moment_measurement_lists(tmp_path):
    stream = SyntheticKernelStream(modules=2, realtime=False, seed=3)
    chunk = stream.read()
    events = [
        TelemetryEvent(timestamp=100.0, name="task", value="go", session_time=1.25),
        TelemetryEvent(timestamp=101.0, name="task", value="stop", session_time=2.25),
    ]
    path = write_snirf(
        tmp_path / "session.snirf",
        chunk.optical_timestamps,
        chunk.moments,
        stream.channels,
        events,
        metadata={
            "subject_id": "P01",
            "operator_name": "operator",
            "wavelengths_nm": [690.0, 905.0],
        },
        eeg_timestamps=chunk.eeg_timestamps,
        eeg=chunk.eeg,
    )
    validation = validate_snirf_structure(path)
    from snirf.pysnirf2 import validateSnirf

    reference_validation = validateSnirf(str(path))
    assert bool(reference_validation)
    assert list(reference_validation.errors) == []
    assert list(reference_validation.warnings) == []
    expected_measurements = len(stream.channels) * 2 * 3
    assert validation["measurements"] == expected_measurements
    assert validation["stimuli"] == 2
    assert validation["auxiliary"] == 64
    with h5py.File(path, "r") as handle:
        assert handle["formatVersion"][()] == b"1.1"
        probe = handle["nirs/probe"]
        assert probe["wavelengths"][:].tolist() == [690.0, 905.0]
        assert probe["momentOrders"][:].tolist() == [0.0, 1.0, 2.0]
        data = handle["nirs/data1"]
        first = data["measurementList1"]
        assert int(first["dataType"][()]) == MOMENT_DATATYPE
        assert first["dataUnit"][()] == b"1"
        second = data["measurementList2"]
        assert int(second["dataTypeIndex"][()]) == 2
        assert second["dataUnit"][()] == b"s"
        time = data["time"][:]
        assert np.isclose(time[0], 0.0)
        assert np.all(np.diff(time) >= 0)
        assert handle["nirs/stim1/name"][()] == b"go"
        assert handle["nirs/stim2/name"][()] == b"stop"
        assert handle["nirs/stim1/data"].shape == (1, 3)
        assert handle["nirs/stim2/data"].shape == (1, 3)
        assert np.isclose(handle["nirs/stim1/data"][0, 0], 1.25)
        assert np.isclose(handle["nirs/stim2/data"][0, 0], 2.25)


def test_write_snirf_converts_kernel_moment_units_to_si(tmp_path):
    stream = SyntheticKernelStream(modules=1, realtime=False, seed=4)
    chunk = stream.read()
    path = write_snirf(
        tmp_path / "units.snirf",
        chunk.optical_timestamps,
        chunk.moments,
        stream.channels,
        metadata={"wavelengths_nm": [690.0, 905.0]},
    )
    with h5py.File(path, "r") as handle:
        series = handle["nirs/data1/dataTimeSeries"][:]
    # channel 0, red wavelength: columns 0, 1, 2 are count, mean time, variance.
    count = chunk.moments[:, 0, 0, 0]
    mean_ps = chunk.moments[:, 0, 0, 1]
    variance_ps2 = chunk.moments[:, 0, 0, 2]
    assert np.allclose(series[:, 0], count, rtol=1e-6)
    assert np.allclose(series[:, 1], mean_ps * 1e-12, rtol=1e-5)
    assert np.allclose(series[:, 2], variance_ps2 * 1e-24, rtol=1e-4)
