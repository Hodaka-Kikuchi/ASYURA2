from ...callback_runtime import *
from ...figure_guard import base_figure_open, require_state
from ...plot_1d import (fmt, fmt_vec, has_data, new_cut_figure, overlay_cut,
                        pad_range, text_or_none, widths_ok)

# The intensities are integrated from the individual data points over exact
# ranges (asyura_gui/cut_tools.py); the output bins are the bins of the map.


def _uv(env):
    u = np.array([float(env.get(k).get()) for k in ('txt9', 'txt10', 'txt11')])
    v = np.array([float(env.get(k).get()) for k in ('txt12', 'txt13', 'txt14')])
    return u, v


def _hkl(env, keys):
    return np.array([float(env.get(k).get()) for k in keys])


def _to_uv(u, v, hkl):
    """(U, V) coefficients of an (h, k, l) point in the scattering plane."""
    return np.dot(np.linalg.pinv(np.vstack((u, v)).T), hkl)


# --------------------------------------------------------------------------
# ℏω cut at an arbitrary (h, k, l)
# --------------------------------------------------------------------------

def _cut_along_E(env):
    """Compute the cut, store it for export and return (energy, label) or None."""
    state = env.get('state')
    u, v = _uv(env)
    hkl_cen = _hkl(env, ('txt_ad02_1', 'txt_ad02_2', 'txt_ad02_3'))
    parp_pm = float(env.get('txt_ad04_1').get())    # along V
    para_pm = float(env.get('txt_ad04_2').get())    # along U
    if not widths_ok(parp_pm, para_pm):
        return None
    c = _to_uv(u, v, hkl_cen)
    state['I_1d_alongE'], state['I_1d_alongE_err'] = point_cut(
        state, ['E'], dict(U=pm_range(c[0], para_pm), V=pm_range(c[1], parp_pm)))
    if not has_data(state['I_1d_alongE']):
        return None
    energy = get_single_crystal_map_energy_axis(state)
    state['I_1d_Ivshw_E'] = energy
    state['I_1d_Ivshw_HKL'] = [[round(h - a*para_pm, 3), round(h + a*para_pm, 3)] for h, a in zip(hkl_cen, u)]
    state['I_1d_Ivshw_hkl'] = [[round(h - a*parp_pm, 3), round(h + a*parp_pm, 3)] for h, a in zip(hkl_cen, v)]
    label = f"{fmt_vec(hkl_cen)} ± {fmt_vec(u*para_pm)} ± {fmt_vec(v*parp_pm)} (r.l.u.)"
    return energy, label


def advanced_1D_alongE(env):
    state = env.get('state')
    out = _cut_along_E(env)
    if out is None:
        return
    energy, label = out
    new_cut_figure(
        state, 'adv1DE', energy, state['I_1d_alongE'], state['I_1d_alongE_err'],
        xlabel="ℏω (meV)", label=label,
        xlim=(text_or_none(env.get('scale_s_Emin_txt')), text_or_none(env.get('scale_s_Emax_txt'))),
        ylim=(text_or_none(env.get('scale_s_Imin_txt')), text_or_none(env.get('scale_s_Imax_txt'))),
        log=env.get('axistype').get() == 1, grid=env.get('gridtype').get() == 1)


def add_advanced_1D_alongE(env):
    state = env.get('state')
    if not base_figure_open(state, 'adv1DE', 'advanced ℏω vs I'):
        return
    out = _cut_along_E(env)
    if out is None:
        return
    energy, label = out
    overlay_cut(state, 'adv1DE', energy, state['I_1d_alongE'], state['I_1d_alongE_err'],
                label=label, log=env.get('axistype').get() == 1)


# --------------------------------------------------------------------------
# Q cut between two arbitrary (h, k, l) points
# --------------------------------------------------------------------------

def _cut_along_Q(env, table_key):
    """Compute the oblique cut, store it for export and return a dict or None.

    The axis with more map bins between the two end points (U or V) is used as
    the abscissa; points within ±pm of the line in the other direction are
    integrated.
    """
    state = env.get('state')
    u, v = _uv(env)
    hw_ini = float(env.get('txt_ad01_1').get())
    hw_fin = float(env.get('txt_ad01_2').get())
    hkl_ini = _hkl(env, ('txt_ad02_1', 'txt_ad02_2', 'txt_ad02_3'))
    hkl_fin = _hkl(env, ('txt_ad03_1', 'txt_ad03_2', 'txt_ad03_3'))
    pm = float(env.get('txt_ad04_1').get())
    if not widths_ok(pm):
        return None
    c1 = _to_uv(u, v, hkl_ini)
    c2 = _to_uv(u, v, hkl_fin)

    grid = {'U': state['QU2'], 'V': state['QV2']}
    idx = {ax: (int(np.abs(grid[ax] - c1[i]).argmin()), int(np.abs(grid[ax] - c2[i]).argmin()))
           for i, ax in enumerate(('U', 'V'))}
    n = {ax: abs(idx[ax][1] - idx[ax][0]) + 1 for ax in ('U', 'V')}

    # one branch only: on a diagonal (equal numbers of bins) U is the abscissa
    x_ax, y_ax = ('U', 'V') if n['U'] >= n['V'] else ('V', 'U')
    ix, iy = (0, 1) if x_ax == 'U' else (1, 0)
    xvec, yvec = (u, v) if x_ax == 'U' else (v, u)
    k0, k1 = sorted(idx[x_ax])
    xg = grid[x_ax]
    Xrange = np.linspace(xg[k0], xg[k1], n[x_ax])

    # (h, k, l) along the line, for export
    if idx[y_ax][0] != idx[y_ax][1]:
        slope = (c1[iy] - c2[iy]) / (c1[ix] - c2[ix])
        Ytable = c2[iy] + slope * (Xrange - c2[ix])
    else:
        Ytable = np.full(len(Xrange), c1[iy])
    state[table_key] = np.outer(Xrange, xvec) + np.outer(Ytable, yvec)

    y_bin = state['Q' + y_ax][1] - state['Q' + y_ax][0]
    _I, _E = point_cut(state, [x_ax], dict(E=(hw_ini, hw_fin)), line_band(x_ax, y_ax, c1, c2, pm, y_bin))
    state['I_1d_alongQ'], state['I_1d_alongQ_err'] = _I[k0:k1+1], _E[k0:k1+1]
    if not has_data(state['I_1d_alongQ']):
        return None

    state['I_1d_IvsHKL_E'] = [hw_ini, hw_fin]
    state['I_1d_IvsHKL_hkl'] = state[table_key].T
    state['I_1d_IvsHKL_HKL'] = [[-pm*a, pm*a] for a in yvec]

    # three tick labels: start, middle and end of the line, as (h, k, l)
    xs = np.linspace(c1[ix], c2[ix], 3)
    ys = np.linspace(c1[iy], c2[iy], 3)
    labels = []
    for xc, yc in zip(xs, ys):
        h, k, l = (np.round(xvec * xc + yvec * yc, 3) + 0.0)
        labels.append(f"[{h:g}, {k:g}, {l:g}]")
    step = xg[1] - xg[0] if len(xg) > 1 else 0.0
    return dict(x=Xrange, xlim=pad_range(c1[ix], c2[ix], step), ticks=(xs, labels),
                label=f"ℏω = {fmt(hw_ini)}–{fmt(hw_fin)} meV, ± {fmt_vec(pm*yvec)} (r.l.u.)")


def advanced_1D_alongQ(env):
    state = env.get('state')
    out = _cut_along_Q(env, 'table_1D')
    if out is None:
        return
    new_cut_figure(
        state, 'adv1DQ', out['x'], state['I_1d_alongQ'], state['I_1d_alongQ_err'],
        xlabel="[H, K, L] (r.l.u.)", label=out['label'], xlim=out['xlim'],
        ylim=(text_or_none(env.get('scale_s_Imin_txt')), text_or_none(env.get('scale_s_Imax_txt'))),
        log=env.get('axistype').get() == 1, grid=env.get('gridtype').get() == 1,
        x_boxes=False, xticks=out['ticks'])


def add_advanced_1D_alongQ(env):
    state = env.get('state')
    if not base_figure_open(state, 'adv1DQ', 'advanced hkl vs I'):
        return
    out = _cut_along_Q(env, 'table')
    if out is None:
        return
    overlay_cut(state, 'adv1DQ', out['x'], state['I_1d_alongQ'], state['I_1d_alongQ_err'],
                label=out['label'], log=env.get('axistype').get() == 1)
