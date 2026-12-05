"""Exact-range cuts from the individual data points (asyura_core.point_cuts)."""

import numpy as np
import pytest

from asyura_core.point_cuts import (PointSet, cut, edges_to_windows, window_sums_1d,
                                    window_sums_2d)


def _data(n=4000, seed=1):
    rng = np.random.default_rng(seed)
    u, v, e = rng.uniform(0, 1, n), rng.uniform(-1, 1, n), rng.uniform(0, 3, n)
    m = rng.uniform(0.5, 1.5, n)
    d = rng.poisson(20, n).astype(float)
    N = 10.0
    return u, v, e, d, m, N


def _brute(d, m, N, sel, f=1.0):
    f = np.broadcast_to(f, d.shape)
    if not sel.any():
        return np.nan, np.nan
    return (N * np.sum(f[sel] * d[sel]) / np.sum(m[sel]),
            N * np.sqrt(np.sum(f[sel] ** 2 * d[sel])) / np.sum(m[sel]))


def test_window_sums_match_brute_force_with_overlap():
    u, v, e, d, m, N = _data()
    lo = np.array([0.0, 0.1, 0.25, 0.9]); hi = np.array([0.2, 0.3, 0.25, 1.0])   # overlap, empty
    s, = window_sums_1d(u, [d], lo, hi)
    for k in range(len(lo)):
        assert s[k] == pytest.approx(d[(u >= lo[k]) & (u < hi[k])].sum(), abs=1e-9)
    ylo, yhi = np.array([-1.0, -0.2]), np.array([0.0, 0.5])
    s2, = window_sums_2d(u, v, [d], lo, hi, ylo, yhi)
    for j in range(2):
        for k in range(len(lo)):
            sel = (u >= lo[k]) & (u < hi[k]) & (v >= ylo[j]) & (v < yhi[j])
            assert s2[j, k] == pytest.approx(d[sel].sum(), abs=1e-9)


def test_cut_uses_exact_ranges_and_ratio_of_sums():
    u, v, e, d, m, N = _data()
    edges = np.linspace(0, 1, 11)
    ps = PointSet(dict(U=u, V=v, E=e), d * N / m, m, N,
                  windows=dict(U=edges_to_windows(edges)))
    mask = ps.range_mask('V', -0.137, 0.211) & ps.range_mask('E', 1.03, 1.71)
    i, err = cut([ps], [mask], ['U'])
    lo, hi = edges_to_windows(edges)
    for k in range(10):
        sel = (u >= lo[k]) & (u < hi[k]) & (v >= -0.137) & (v <= 0.211) & (e >= 1.03) & (e <= 1.71)
        bi, be = _brute(d, m, N, sel)
        assert i[k] == pytest.approx(bi, rel=1e-12)
        assert err[k] == pytest.approx(be, rel=1e-12)


def test_zero_width_selects_the_nearest_bin():
    u, v, e, d, m, N = _data()
    edges = np.linspace(-1, 1, 9)
    ps = PointSet(dict(U=u, V=v, E=e), d * N / m, m, N, windows=dict(V=edges_to_windows(edges)))
    sel = ps.range_mask('V', 0.3, 0.3)
    assert np.array_equal(sel, (v >= 0.25) & (v < 0.5))


def test_background_subtraction_and_factors():
    u, v, e, d, m, N = _data(seed=2)
    _, _, _, db, mb, _ = _data(seed=3)
    win = dict(E=edges_to_windows(np.linspace(0, 3, 7)))
    fg = PointSet(dict(U=u, E=e), d * N / m, m, N, factor=0.8, windows=win,
                  window_factor=dict(E=np.full(6, 0.8)))
    bg = PointSet(dict(U=u, E=e), db * N / mb, mb, N, factor=0.3, windows=win,
                  window_factor=dict(E=np.full(6, 0.3)))
    sel = (u >= 0.2) & (u <= 0.6)
    i, err = cut([fg, bg], [sel, sel], ['E'])
    lo, hi = win['E']
    for k in range(6):
        s = sel & (e >= lo[k]) & (e < hi[k])
        fi, fe = _brute(d, m, N, s, 0.8)
        bi, be = _brute(db, mb, N, s, 0.3)
        assert i[k] == pytest.approx(fi - bi, rel=1e-12)
        assert err[k] == pytest.approx(np.hypot(fe, be), rel=1e-12)
    # integrated over all energies: per-point factor
    i0, e0 = cut([fg], [sel], [])
    assert float(i0) == pytest.approx(_brute(d, m, N, sel, 0.8)[0], rel=1e-12)


def test_empty_window_is_nan():
    u, v, e, d, m, N = _data()
    ps = PointSet(dict(U=u), d * N / m, m, N,
                  windows=dict(U=(np.array([2.0, 0.0]), np.array([3.0, 0.5]))))
    i, err = cut([ps], [None], ['U'])
    assert np.isnan(i[0]) and np.isnan(err[0]) and np.isfinite(i[1])
