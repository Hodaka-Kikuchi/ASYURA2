"""Exact-range cuts for the Slicing Mode (single crystal) and the powder mode.

``data_box`` / ``pow_data_box`` store the settings of the current map (bins,
smoothing widths, background scale or detailed-balance temperatures) with
``record_cut_setup``.  The 1D/2D views and the Advanced views then integrate
the converted data points over the requested ranges with ``point_cut``
instead of combining whole cells of the map, so that the integration ranges
are used exactly, independent of the bin size.
"""

import numpy as np

from asyura_core.point_cuts import PointSet, cut, edges_to_windows, energy_bin_edges

_KB_FACTOR = 11.60497   # 1 meV / k_B in K
_KEYS = {'sc': 'cut_setup', 'powder': 'pow_cut_setup'}


def _db_factor(energy, temperature):
    return 1.0 - np.exp(-_KB_FACTOR * np.asarray(energy, dtype=float) / float(temperature))


def float_or(widget, default):
    try:
        return float(widget.get())
    except (AttributeError, TypeError, ValueError):
        return default


def _energy_windows(recorded, energy, box):
    """Windows of a smoothed map as recorded, else the edges of the plain map."""
    lo, hi = recorded
    if lo is not None and len(lo) and np.all(np.isfinite(lo)) and np.all(np.isfinite(hi)):
        return np.asarray(lo, float), np.asarray(hi, float)
    return edges_to_windows(energy_bin_edges(energy, box[3, :]))


def _q_windows(edges, d):
    edges = np.asarray(edges, dtype=float)
    if d == 0:
        return edges_to_windows(edges)
    return edges[:-1] - d, edges[1:] + d


def record_cut_setup(state, *, csx, bg_scale, t_fg, t_bg, nan_rule,
                     du, dv, sb_du, sb_dv, fg_energy_windows, bg_energy_windows):
    """Remember how the single-crystal map was made (end of data_box)."""
    energy = np.asarray(state['map_energylist'], dtype=float)
    nu, nv = float(state['NU1']), float(state['NV1'])
    setup = dict(csx=csx, bg_scale=bg_scale, t_fg=t_fg, t_bg=t_bg, nan_rule=nan_rule,
                 energy=energy,
                 coords=lambda box: dict(U=box[0, :] / nu, V=box[1, :] / nv, E=box[3, :]),
                 fg_windows=dict(E=_energy_windows(fg_energy_windows, energy, state['databox']),
                                 U=_q_windows(state['QU'], du), V=_q_windows(state['QV'], dv)))
    if state.get('sb_databox') is not None:
        setup['bg_windows'] = dict(E=_energy_windows(bg_energy_windows, energy, state['sb_databox']),
                                   U=_q_windows(state['QU'], sb_du), V=_q_windows(state['QV'], sb_dv))
    state['cut_setup'] = setup


def record_powder_cut_setup(state, *, csx, bg_scale, t_fg, t_bg, nan_rule,
                            dq, sb_dq, fg_energy_windows, bg_energy_windows):
    """Remember how the powder map was made (end of pow_data_box)."""
    energy = np.asarray(state['energylist'], dtype=float).copy()
    setup = dict(csx=csx, bg_scale=bg_scale, t_fg=t_fg, t_bg=t_bg, nan_rule=nan_rule,
                 energy=energy,
                 coords=lambda box: dict(Q=box[2, :], E=box[3, :]),
                 fg_windows=dict(E=_energy_windows(fg_energy_windows, energy, state['databox']),
                                 Q=_q_windows(state['Q'], dq)))
    if state.get('sb_databox') is not None:
        setup['bg_windows'] = dict(E=_energy_windows(bg_energy_windows, energy, state['sb_databox']),
                                   Q=_q_windows(state['Q'], sb_dq))
    state['pow_cut_setup'] = setup


def _point_set(state, setup, box, monitor, windows, scale, temperature):
    energy = setup['energy']
    coords = setup['coords'](box)
    if setup['csx'] == 2:
        # detailed-balance factor of the energy bin a point belongs to
        order = np.argsort(energy)
        mid = (energy[order][:-1] + energy[order][1:]) / 2
        nearest = order[np.searchsorted(mid, coords['E'])]
        factor = _db_factor(energy[nearest], temperature)
        window_factor = dict(E=_db_factor(energy, temperature))
    else:
        factor = np.full(box.shape[1], float(scale))
        window_factor = dict(E=np.full(len(windows['E'][0]), float(scale)))
    return PointSet(coords, box[4, :], monitor, state['N_mcu'], factor=factor,
                    windows=windows, window_factor=window_factor)


def _datasets(state, mode):
    setup = state.get(_KEYS[mode])
    if setup is None:
        raise KeyError(_KEYS[mode])      # shown as "Please bin the data first"
    key = (id(state['databox']), id(state.get('sb_databox')), id(setup))
    cache_key = '_cut_points_' + mode
    cached = state.get(cache_key)
    if cached is not None and cached[0] == key:
        return cached[1]
    fg = _point_set(state, setup, state['databox'], state['monitorbox'],
                    setup['fg_windows'], 1.0, setup['t_fg'])
    bg = None
    if 'bg_windows' in setup and state.get('sb_databox') is not None:
        bg = _point_set(state, setup, state['sb_databox'], state['sb_monitorbox'],
                        setup['bg_windows'], setup['bg_scale'], setup['t_bg'])
    state[cache_key] = (key, (fg, bg))
    return fg, bg


def point_cut(state, binned, ranges, extra_mask=None, mode='sc'):
    """Intensity and error of a cut or slice from the individual data points.

    binned : list of 0-2 axis names ('E', 'U', 'V'; powder: 'E', 'Q').
             The output bins are the bins of the map (including its smoothing).
    ranges : dict axis -> (lo, hi): integration range lo <= x <= hi;
             hi <= lo selects the single map bin nearest to lo.
    extra_mask : optional function(coords) -> bool array, e.g. a band
             around an oblique line (Advanced views).
    """
    fg, bg = _datasets(state, mode)
    sets = [fg] if bg is None else [fg, bg]
    masks = []
    for ds in sets:
        m = np.ones(ds.d.shape, dtype=bool)
        for axis, (lo, hi) in ranges.items():
            m &= ds.range_mask(axis, float(lo), float(hi))
        if extra_mask is not None:
            m &= extra_mask(ds.coords)
        masks.append(m)
    return cut(sets, masks, list(binned), state[_KEYS[mode]]['nan_rule'])


def pm_range(center, pm):
    """(lo, hi) for center +- pm; pm == 0 selects the nearest map bin."""
    center, pm = float(center), abs(float(pm))
    return (center - pm, center + pm) if pm > 0 else (center, center)


def line_band(x_axis, y_axis, p1, p2, pm, y_bin):
    """Mask function for |y - y_line(x)| <= pm around the line p1-p2 in (U, V).

    p1, p2 are (U, V); x_axis/y_axis are 'U'/'V'.  pm == 0 uses half the bin
    width ``y_bin`` (one bin thick).
    """
    ix, iy = (0, 1) if x_axis == 'U' else (1, 0)
    x1, y1, x2, y2 = p1[ix], p1[iy], p2[ix], p2[iy]
    half = abs(float(pm)) if pm else abs(float(y_bin)) / 2

    def mask(coords):
        x, y = coords[x_axis], coords[y_axis]
        if abs(x2 - x1) > 1e-12:
            yl = y1 + (y2 - y1) / (x2 - x1) * (x - x1)
        else:
            yl = np.full_like(x, y1)
        return np.abs(y - yl) <= half
    return mask
