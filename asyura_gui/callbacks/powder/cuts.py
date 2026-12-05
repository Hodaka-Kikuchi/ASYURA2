from ...callback_runtime import *
from ...figure_guard import base_figure_open, require_state
from ...plot_1d import (fmt, has_data, new_cut_figure, overlay_cut, text_or_none,
                        widths_ok)

# The intensities are integrated from the individual data points over exact
# ranges (asyura_gui/cut_tools.py); the output bins are the bins of the map.


def _cut_E(env):
    state = env.get('state')
    Qc = float(env.get('txt11_p').get())
    Qpm = float(env.get('txt12_p').get())
    if not widths_ok(Qpm):
        return None
    state['Ipow_1dei'], state['Ipowerr_1dei'] = point_cut(state, ['E'], dict(Q=pm_range(Qc, Qpm)), mode='powder')
    if not has_data(state['Ipow_1dei']):
        return None
    state['elist'] = state['energylist']
    state['qlist'] = [Qc - Qpm, Qc + Qpm]
    return f"Q = {fmt(Qc)} ± {fmt(Qpm)} Å$^{{-1}}$"


def _cut_Q(env):
    state = env.get('state')
    Ec = float(env.get('txt13_p').get())
    Epm = float(env.get('txt14_p').get())
    if not widths_ok(Epm):
        return None
    state['Ipow_1dqi'], state['Ipowerr_1dqi'] = point_cut(state, ['Q'], dict(E=pm_range(Ec, Epm)), mode='powder')
    if not has_data(state['Ipow_1dqi']):
        return None
    state['elist2'] = [Ec - Epm, Ec + Epm]
    state['qlist2'] = state['Q2']
    return f"ℏω = {fmt(Ec)} ± {fmt(Epm)} meV"


def show_1D_EvsI(env):
    state = env.get('state')
    label = _cut_E(env)
    if label is None:
        return
    new_cut_figure(
        state, 'oneDPE', state['energylist'], state['Ipow_1dei'], state['Ipowerr_1dei'],
        xlabel="ℏω (meV)", label=label, mode='powder',
        xlim=(text_or_none(env.get('scale_p_Emin_txt')), text_or_none(env.get('scale_p_Emax_txt'))),
        ylim=(text_or_none(env.get('scale_p_Imin_txt')), text_or_none(env.get('scale_p_Imax_txt'))),
        log=env.get('axistypep').get() == 1, grid=env.get('gridtypep').get() == 1)


def btn_click_1DPE(env):
    state = env.get('state')
    if not base_figure_open(state, 'oneDPE', 'ℏω vs I (powder)'):
        return
    label = _cut_E(env)
    if label is None:
        return
    overlay_cut(state, 'oneDPE', state['energylist'], state['Ipow_1dei'], state['Ipowerr_1dei'],
                label=label, log=env.get('axistypep').get() == 1)


def show_1D_QvsI(env):
    state = env.get('state')
    label = _cut_Q(env)
    if label is None:
        return
    new_cut_figure(
        state, 'oneDPQ', state['Q2'], state['Ipow_1dqi'], state['Ipowerr_1dqi'],
        xlabel="Q (Å$^{-1}$)", label=label, mode='powder',
        xlim=(text_or_none(env.get('scale_p_Qmin_txt')), text_or_none(env.get('scale_p_Qmax_txt'))),
        ylim=(text_or_none(env.get('scale_p_Imin_txt')), text_or_none(env.get('scale_p_Imax_txt'))),
        log=env.get('axistypep').get() == 1, grid=env.get('gridtypep').get() == 1)


def btn_click_1DPQ(env):
    state = env.get('state')
    if not base_figure_open(state, 'oneDPQ', 'Q vs I (powder)'):
        return
    label = _cut_Q(env)
    if label is None:
        return
    overlay_cut(state, 'oneDPQ', state['Q2'], state['Ipow_1dqi'], state['Ipowerr_1dqi'],
                label=label, log=env.get('axistypep').get() == 1)
