"""Cuts and slices integrated over exact ranges of the individual data points.

The 3D grid ``state['I']`` is convenient for display, but integrating a cut
by selecting whole grid cells rounds the integration range to the cell
boundaries (up to half a bin on each side).  The functions here integrate
the converted data points themselves, so that an integration range such as
``U = 0.33 +- 0.05`` is used exactly, independent of the bin size.

Statistics are the same as for a single bin [Eq. (12) of the ASYURA paper]:

    I   = N * sum(f_i D_i)        / sum(M_i)
    err = N * sqrt(sum(f_i^2 D_i)) / sum(M_i)

where D_i is the detector count, M_i the sensitivity-corrected monitor,
N the nominal monitor and f_i an optional scale factor (background scale
factor or detailed-balance factor).  Foreground and background are integrated
separately over the same range and then subtracted.

Conventions
-----------
* An integration range ``(lo, hi)`` with ``hi > lo`` selects the points with
  ``lo <= x <= hi``.
* Output bins ("windows") select ``lo <= x < hi``; windows may overlap
  (window smoothing).  The windows are taken from the map grid, so that a cut
  has the same bins and smoothing as the maps.
"""

from __future__ import annotations

import numpy as np


def energy_bin_edges(energy_list, energy_values):
    """Energy bin edges used for the (unsmoothed) single-crystal map.

    Same rule as ``bin_single_crystal_data``: mid-points between the energy
    centres, extended by half a step at both ends; a single energy uses the
    range of the measured energies.
    """
    energy = np.asarray(energy_list, dtype=float)
    if len(energy) != 1:
        mid = (energy[:-1] + energy[1:]) / 2
        edges = np.insert(mid, 0, energy[0] - (mid[0] - energy[0]))
        return np.append(edges, energy[-1] + (energy[-1] - mid[-1]))
    values = np.asarray(energy_values, dtype=float)
    return np.array([np.nanmin(values), np.nanmax(values)])


def edges_to_windows(edges):
    """Contiguous windows [e_k, e_k+1); the last one also includes its upper edge."""
    edges = np.asarray(edges, dtype=float)
    lo, hi = edges[:-1].copy(), edges[1:].copy()
    if len(hi):
        hi[-1] = np.nextafter(hi[-1], np.inf)
    return lo, hi


# ---------------------------------------------------------------- summation
def window_sums_1d(x, weights, lo, hi):
    """Sums of each weight array over the windows lo <= x < hi."""
    order = np.argsort(x, kind="mergesort")
    xs = x[order]
    i0 = np.searchsorted(xs, np.asarray(lo, dtype=float), side="left")
    i1 = np.searchsorted(xs, np.asarray(hi, dtype=float), side="left")
    out = []
    for w in weights:
        c = np.concatenate([[0.0], np.cumsum(w[order])])
        s = c[i1] - c[i0]
        s[i1 <= i0] = 0.0
        out.append(s)
    return out


def window_sums_2d(x, y, weights, xlo, xhi, ylo, yhi):
    """Sums over windows (ylo <= y < yhi) x (xlo <= x < xhi).

    Returns arrays of shape (len(ylo), len(xlo)).  Points are accumulated
    once into the fine grid formed by all window edges, and every window is
    read from a summed-area table, so overlapping windows cost nothing extra.
    """
    xlo, xhi = np.asarray(xlo, dtype=float), np.asarray(xhi, dtype=float)
    ylo, yhi = np.asarray(ylo, dtype=float), np.asarray(yhi, dtype=float)
    ex = np.unique(np.concatenate([xlo, xhi]))
    ey = np.unique(np.concatenate([ylo, yhi]))
    ncx, ncy = len(ex) - 1, len(ey) - 1
    ix = np.searchsorted(ex, x, side="right") - 1
    iy = np.searchsorted(ey, y, side="right") - 1
    inside = (ix >= 0) & (ix < ncx) & (iy >= 0) & (iy < ncy)
    flat = iy[inside] * ncx + ix[inside]
    px0, px1 = np.searchsorted(ex, xlo), np.searchsorted(ex, xhi)
    py0, py1 = np.searchsorted(ey, ylo), np.searchsorted(ey, yhi)
    out = []
    for w in weights:
        grid = np.bincount(flat, weights=w[inside], minlength=max(ncx * ncy, 0))
        table = np.zeros((ncy + 1, ncx + 1))
        if ncx > 0 and ncy > 0:
            table[1:, 1:] = grid.reshape(ncy, ncx).cumsum(axis=0).cumsum(axis=1)
        s = table[py1][:, px1] - table[py0][:, px1] - table[py1][:, px0] + table[py0][:, px0]
        s = np.where((py1 > py0)[:, None] & (px1 > px0)[None, :], s, 0.0)
        out.append(s)
    return out


# ---------------------------------------------------------------- data sets
class PointSet:
    """Converted data points of one data set (foreground or background).

    Parameters
    ----------
    coords : dict of name -> array (e.g. 'U', 'V', 'E')
    intensity, monitor : per-point normalized intensity I_i and monitor M_i
    nominal_monitor : N, with I_i = N * D_i / M_i
    factor : per-point scale factor f_i (None for 1)
    windows : dict of name -> (lo, hi) arrays, the grid bins of each axis
    window_factor : dict of name -> per-window factor along that axis.  When
        a cut is binned along such an axis, the factor of the window is used
        instead of the per-point factor (as for the map, whose detailed-balance
        factor belongs to the energy bin).
    """

    def __init__(self, coords, intensity, monitor, nominal_monitor,
                 factor=None, windows=None, window_factor=None):
        intensity = np.asarray(intensity, dtype=float)
        monitor = np.asarray(monitor, dtype=float)
        coords = {k: np.asarray(v, dtype=float) for k, v in coords.items()}
        valid = np.isfinite(intensity) & np.isfinite(monitor) & (monitor > 0)
        for c in coords.values():
            valid &= np.isfinite(c)
        self.N = float(nominal_monitor)
        self.coords = {k: v[valid] for k, v in coords.items()}
        self.d = intensity[valid] * monitor[valid] / self.N      # raw counts D_i
        self.m = monitor[valid]
        f = np.ones(valid.sum()) if factor is None else np.broadcast_to(
            np.asarray(factor, dtype=float), valid.shape)[valid]
        self.f = np.asarray(f, dtype=float)
        self.windows = windows or {}
        self.window_factor = window_factor or {}

    def window_index(self, axis, value):
        """Index of the grid bin whose centre is closest to ``value``."""
        lo, hi = self.windows[axis]
        hi_c = np.where(np.isfinite(hi), hi, lo)
        return int(np.argmin(np.abs((lo + hi_c) / 2 - value)))

    def range_mask(self, axis, lo, hi):
        """Points with lo <= x <= hi; for hi <= lo the grid bin nearest to lo."""
        x = self.coords[axis]
        if hi > lo:
            return (x >= lo) & (x <= hi)
        k = self.window_index(axis, lo)
        wlo, whi = self.windows[axis]
        return (x >= wlo[k]) & (x < whi[k])

    def sums(self, mask, binned):
        """sum(f D), sum(f^2 D), sum(M) over the selected points.

        ``binned`` is a list of 0-2 axis names; the result has one dimension
        per binned axis, in the given order (first = rows).
        """
        sel = np.ones(self.d.shape, dtype=bool) if mask is None else mask
        use_window_factor = [a for a in binned if a in self.window_factor]
        f = np.ones(sel.sum()) if use_window_factor else self.f[sel]
        d, m = self.d[sel], self.m[sel]
        # the point count tells empty windows apart from round-off in the
        # cumulative sums (window sums are differences of large totals)
        weights = [f * d, f * f * d, m, np.ones_like(m)]
        if not binned:
            s = [np.array(np.sum(w)) for w in weights]
        elif len(binned) == 1:
            lo, hi = self.windows[binned[0]]
            s = window_sums_1d(self.coords[binned[0]][sel], weights, lo, hi)
        else:
            ylo, yhi = self.windows[binned[0]]
            xlo, xhi = self.windows[binned[1]]
            s = window_sums_2d(self.coords[binned[1]][sel], self.coords[binned[0]][sel],
                               weights, xlo, xhi, ylo, yhi)
        s1, s2, sm, n = s
        empty = n < 0.5
        # snap round-off of the cumulative sums (relative to the totals) to 0
        s1, s2, sm = (np.where(empty | (np.abs(a) <= 1e-12 * np.sum(np.abs(w))), 0.0, a)
                      for a, w in zip((s1, s2, sm), weights[:3]))
        for k, axis in enumerate(binned):
            if axis in use_window_factor:
                wf = np.asarray(self.window_factor[axis], dtype=float)
                shape = [1] * len(binned)
                shape[k] = len(wf)
                wf = wf.reshape(shape)
                s1, s2 = s1 * wf, s2 * wf * wf
        return s1, s2, sm

    def intensity(self, mask, binned):
        s1, s2, sm = self.sums(mask, binned)
        with np.errstate(divide="ignore", invalid="ignore"):
            i = np.where(sm > 0, self.N * s1 / sm, np.nan)
            e = np.where((sm > 0) & (s2 >= 0), self.N * np.sqrt(np.abs(s2)) / sm, np.nan)
        return i, e


def subtract(fg, bg, nan_rule=0):
    """Foreground minus background with the map's NaN rule.

    nan_rule 0: the result is NaN only where both are NaN;
    nan_rule 1: NaN where either is NaN.
    """
    (i_f, e_f), (i_b, e_b) = fg, bg
    i = np.nan_to_num(i_f, nan=0.0) - np.nan_to_num(i_b, nan=0.0)
    e = np.sqrt(np.nan_to_num(e_f, nan=0.0) ** 2 + np.nan_to_num(e_b, nan=0.0) ** 2)
    i, e = np.asarray(i, dtype=float), np.asarray(e, dtype=float)
    if nan_rule == 1:
        bad = np.isnan(i_f) | np.isnan(i_b)
        bad_e = np.isnan(e_f) | np.isnan(e_b)
    else:
        bad = np.isnan(i_f) & np.isnan(i_b)
        bad_e = np.isnan(e_f) & np.isnan(e_b)
    i = np.where(bad, np.nan, i)
    e = np.where(bad_e, np.nan, e)
    return i, e


def cut(datasets, masks, binned, nan_rule=0):
    """Integrated intensity of a cut or slice.

    ``datasets`` is [foreground] or [foreground, background]; ``masks`` holds
    the corresponding point selections (None = all points).
    """
    fg = datasets[0].intensity(masks[0], binned)
    if len(datasets) == 1 or datasets[1] is None:
        return fg
    bg = datasets[1].intensity(masks[1], binned)
    return subtract(fg, bg, nan_rule)
