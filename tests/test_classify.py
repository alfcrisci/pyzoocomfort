import numpy as np
import xarray as xr

from pyzoocomfort import classify_wbgt, hours_at_risk, max_consecutive_risk


def _make_wbgt(values_per_hour):
    """Crea un DataArray 1x1 spaziale, con una dimensione time."""
    n = len(values_per_hour)
    data = np.array(values_per_hour, dtype=float).reshape(n, 1, 1)
    return xr.DataArray(
        data,
        dims=("time", "y", "x"),
        coords={"time": np.arange(n)},
    )


def test_classify_wbgt_horse():
    wbgt = _make_wbgt([20, 29, 31, 34])
    r_class = classify_wbgt(wbgt, "horse")
    assert r_class.sizes["time"] == 4
    vals = r_class.values.flatten()
    assert vals[0] == 1  # 20C -> nessun rischio
    assert vals[3] == 5  # 34C -> da evitare


def test_hours_at_risk_counts_correctly():
    r_class = _make_wbgt([1, 2, 3, 3, 4]).astype(int)
    r_class.name = "dummy"
    out = hours_at_risk(r_class, level=3)
    assert float(out.values.flatten()[0]) == 3  # ore con livello >= 3: 3,3,4


def test_max_consecutive_risk_finds_longest_run():
    r_class = _make_wbgt([1, 3, 3, 3, 1, 3]).astype(int)
    out = max_consecutive_risk(r_class, level=3)
    assert int(out.values.flatten()[0]) == 3


def test_max_consecutive_risk_no_run():
    r_class = _make_wbgt([1, 1, 1, 1]).astype(int)
    out = max_consecutive_risk(r_class, level=3)
    assert int(out.values.flatten()[0]) == 0
