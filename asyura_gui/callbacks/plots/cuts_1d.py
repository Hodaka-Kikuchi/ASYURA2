from ...callback_runtime import *
from ...figure_guard import base_figure_open, require_state
from ...plot_1d import (fmt, has_data, new_cut_figure, overlay_cut, text_or_none,
                        widths_ok)

# The intensities are integrated from the individual data points over exact
# ranges (asyura_gui/cut_tools.py); the output bins are the bins of the map.


def _label_E(ul, Uc, Upm, vl, Vc, Vpm):
    return f"{ul} = {fmt(Uc)} ± {fmt(Upm)}, {vl} = {fmt(Vc)} ± {fmt(Vpm)} (r.l.u.)"


def _label_Q(Ec, Epm, ql, Qc, Qpm):
    return f"ℏω = {fmt(Ec)} ± {fmt(Epm)} meV, {ql} = {fmt(Qc)} ± {fmt(Qpm)} (r.l.u.)"


def _store_E(state, energy_axis, Uc, Upm, Vc, Vpm, u, v):
    state['Erange_1d_Ivshw'] = energy_axis.copy()
    state['Urange_1d_Ivshw'] = [[c*(Uc - Upm), c*(Uc + Upm)] for c in u]
    state['Vrange_1d_Ivshw'] = [[c*(Vc - Vpm), c*(Vc + Vpm)] for c in v]


def _store_U(state, Ec, Epm, Vc, Vpm, u, v):
    state['Erange_1d_IvsU'] = [Ec - Epm, Ec + Epm]
    state['Urange_1d_IvsU'] = [c*state['QU2'] for c in u]
    state['Vrange_1d_IvsU'] = [[c*(Vc - Vpm), c*(Vc + Vpm)] for c in v]


def _store_V(state, Ec, Epm, Uc, Upm, u, v):
    state['Erange_1d_IvsV'] = [Ec - Epm, Ec + Epm]
    state['Urange_1d_IvsV'] = [[c*(Uc - Upm), c*(Uc + Upm)] for c in u]
    state['Vrange_1d_IvsV'] = [c*state['QV2'] for c in v]


def _uv(env):
    u = [float(env.get(k).get()) for k in ('txt9', 'txt10', 'txt11')]
    v = [float(env.get(k).get()) for k in ('txt12', 'txt13', 'txt14')]
    return u, v


def constQmap_1D(env):
    state = env.get('state')
    energy_axis = get_single_crystal_map_energy_axis(state)
    Uc = float(env.get('txt_1d_3').get())
    Upm = float(env.get('txt_1d_4').get())
    Vc = float(env.get('txt_1d_5').get())
    Vpm = float(env.get('txt_1d_6').get())
    if not widths_ok(Upm, Vpm):
        return
    state['I_hw1d2'], state['Ierr_hw1d2'] = point_cut(state, ['E'], dict(U=pm_range(Uc, Upm), V=pm_range(Vc, Vpm)))
    if not has_data(state['I_hw1d2']):
        return
    u, v = _uv(env)
    _store_E(state, energy_axis, Uc, Upm, Vc, Vpm, u, v)
    new_cut_figure(
        state, 'oneDE', energy_axis, state['I_hw1d2'], state['Ierr_hw1d2'],
        xlabel="ℏω (meV)",
        label=_label_E(env.get('txt_ul').get(), Uc, Upm, env.get('txt_vl').get(), Vc, Vpm),
        xlim=(text_or_none(env.get('scale_s_Emin_txt')), text_or_none(env.get('scale_s_Emax_txt'))),
        ylim=(text_or_none(env.get('scale_s_Imin_txt')), text_or_none(env.get('scale_s_Imax_txt'))),
        log=env.get('axistype').get() == 1, grid=env.get('gridtype').get() == 1)


def constQmap_1D2(env):
    state = env.get('state')
    if not base_figure_open(state, 'oneDE', 'ℏω vs I'):
        return
    energy_axis = get_single_crystal_map_energy_axis(state)
    Uc = float(env.get('txt_1d_3').get())
    Upm = float(env.get('txt_1d_4').get())
    Vc = float(env.get('txt_1d_5').get())
    Vpm = float(env.get('txt_1d_6').get())
    if not widths_ok(Upm, Vpm):
        return
    state['I_hw1d2'], state['Ierr_hw1d2'] = point_cut(state, ['E'], dict(U=pm_range(Uc, Upm), V=pm_range(Vc, Vpm)))
    if not has_data(state['I_hw1d2']):
        return
    u, v = _uv(env)
    _store_E(state, energy_axis, Uc, Upm, Vc, Vpm, u, v)
    overlay_cut(state, 'oneDE', energy_axis, state['I_hw1d2'], state['Ierr_hw1d2'],
                label=_label_E(env.get('txt_ul').get(), Uc, Upm, env.get('txt_vl').get(), Vc, Vpm),
                log=env.get('axistype').get() == 1)


def constE_1D_U(env):
    state = env.get('state')
    Ec = float(env.get('txt_1d_1').get())
    Epm = float(env.get('txt_1d_2').get())
    Vc = float(env.get('txt_1d_5').get())
    Vpm = float(env.get('txt_1d_6').get())
    if not widths_ok(Epm, Vpm):
        return
    state['I_1DU'], state['Ierr_1DU'] = point_cut(state, ['U'], dict(E=pm_range(Ec, Epm), V=pm_range(Vc, Vpm)))
    if not has_data(state['I_1DU']):
        return
    u, v = _uv(env)
    _store_U(state, Ec, Epm, Vc, Vpm, u, v)
    new_cut_figure(
        state, 'oneDU', state['QU2'], state['I_1DU'], state['Ierr_1DU'],
        xlabel=str(state['Ulabel']) + ' (r.l.u.)',
        label=_label_Q(Ec, Epm, env.get('txt_vl').get(), Vc, Vpm),
        xlim=(text_or_none(env.get('scale_s_Umin_txt')), text_or_none(env.get('scale_s_Umax_txt'))),
        ylim=(text_or_none(env.get('scale_s_Imin_txt')), text_or_none(env.get('scale_s_Imax_txt'))),
        log=env.get('axistype').get() == 1, grid=env.get('gridtype').get() == 1)


def constE_1D_U2(env):
    state = env.get('state')
    if not base_figure_open(state, 'oneDU', 'the 1D cut along U (e.g. H vs I)'):
        return
    Ec = float(env.get('txt_1d_1').get())
    Epm = float(env.get('txt_1d_2').get())
    Vc = float(env.get('txt_1d_5').get())
    Vpm = float(env.get('txt_1d_6').get())
    if not widths_ok(Epm, Vpm):
        return
    state['I_1DU'], state['Ierr_1DU'] = point_cut(state, ['U'], dict(E=pm_range(Ec, Epm), V=pm_range(Vc, Vpm)))
    if not has_data(state['I_1DU']):
        return
    u, v = _uv(env)
    _store_U(state, Ec, Epm, Vc, Vpm, u, v)
    overlay_cut(state, 'oneDU', state['QU2'], state['I_1DU'], state['Ierr_1DU'],
                label=_label_Q(Ec, Epm, env.get('txt_vl').get(), Vc, Vpm),
                log=env.get('axistype').get() == 1)


def constE_1D_V(env):
    state = env.get('state')
    Ec = float(env.get('txt_1d_1').get())
    Epm = float(env.get('txt_1d_2').get())
    Uc = float(env.get('txt_1d_3').get())
    Upm = float(env.get('txt_1d_4').get())
    if not widths_ok(Epm, Upm):
        return
    state['I_1DV'], state['Ierr_1DV'] = point_cut(state, ['V'], dict(E=pm_range(Ec, Epm), U=pm_range(Uc, Upm)))
    if not has_data(state['I_1DV']):
        return
    u, v = _uv(env)
    _store_V(state, Ec, Epm, Uc, Upm, u, v)
    new_cut_figure(
        state, 'oneDV', state['QV2'], state['I_1DV'], state['Ierr_1DV'],
        xlabel=str(state['Vlabel']) + ' (r.l.u.)',
        label=_label_Q(Ec, Epm, env.get('txt_ul').get(), Uc, Upm),
        xlim=(text_or_none(env.get('scale_s_Vmin_txt')), text_or_none(env.get('scale_s_Vmax_txt'))),
        ylim=(text_or_none(env.get('scale_s_Imin_txt')), text_or_none(env.get('scale_s_Imax_txt'))),
        log=env.get('axistype').get() == 1, grid=env.get('gridtype').get() == 1)


def constE_1D_V2(env):
    state = env.get('state')
    if not base_figure_open(state, 'oneDV', 'the 1D cut along V (e.g. K vs I)'):
        return
    Ec = float(env.get('txt_1d_1').get())
    Epm = float(env.get('txt_1d_2').get())
    Uc = float(env.get('txt_1d_3').get())
    Upm = float(env.get('txt_1d_4').get())
    if not widths_ok(Epm, Upm):
        return
    state['I_1DV'], state['Ierr_1DV'] = point_cut(state, ['V'], dict(E=pm_range(Ec, Epm), U=pm_range(Uc, Upm)))
    if not has_data(state['I_1DV']):
        return
    u, v = _uv(env)
    _store_V(state, Ec, Epm, Uc, Upm, u, v)
    overlay_cut(state, 'oneDV', state['QV2'], state['I_1DV'], state['Ierr_1DV'],
                label=_label_Q(Ec, Epm, env.get('txt_ul').get(), Uc, Upm),
                log=env.get('axistype').get() == 1)
