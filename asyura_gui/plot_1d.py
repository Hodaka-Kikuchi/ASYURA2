"""Shared drawing helpers for the 1D cut windows.

Used by the Slicing-Mode 1D cuts, the Advanced 1D cuts and the powder 1D cuts,
so that all of them look and behave the same:

* data are drawn as open circles with error bars, without connecting lines;
* the automatic y range covers every point including its error bar, so that
  negative (background-subtracted) intensities are not hidden, and it stays
  positive on a log axis;
* an 'add' overlay widens the y range when the new curve does not fit, unless
  the user has fixed the range (main-window I range or the yMin/yMax boxes);
* the y-axis label follows the Intensity Type (S or chi'');
* an empty cut or a negative integration width is reported instead of the
  button silently doing nothing.
"""

import numpy as np
import matplotlib.pyplot as plt
from tkinter import messagebox

from .text_entry import SelectableTextBox as TextBox

POINT_STYLE = dict(fmt='o', markersize=5, markerfacecolor='none',
                   capsize=3, elinewidth=1)

_SETUP_KEYS = {'sc': 'cut_setup', 'powder': 'pow_cut_setup'}


def fmt(x):
    """Compact number for labels: 0.3 -> '0.3', 1.0 -> '1'."""
    return f"{float(x):g}"


def fmt_vec(values):
    return "[" + ", ".join(fmt(v) for v in values) + "]"


def intensity_label(state, mode='sc'):
    setup = state.get(_SETUP_KEYS[mode]) or {}
    return "χ″ (a. u.)" if setup.get('csx') == 2 else "Intensity (a. u.)"


def widths_ok(*widths):
    """False (and a message) if an integration width is negative."""
    if any(float(w) < 0 for w in widths):
        messagebox.showinfo("ASYURA", "The integration widths (±) must be 0 or positive.")
        return False
    return True


def has_data(values):
    """False (and a message) if the cut contains no finite value."""
    if np.any(np.isfinite(np.asarray(values, dtype=float))):
        return True
    messagebox.showinfo("ASYURA", "No data points were found in the specified range.\n"
                                  "Please check the cut position and the integration widths.")
    return False


def text_or_none(widget):
    """Float in an entry of the main window, or None if it is empty or invalid."""
    try:
        text = widget.get().strip()
        return float(text) if text else None
    except (AttributeError, ValueError):
        return None


def auto_xlim(x):
    """Data range padded by half a step, so that the end points are not cut."""
    x = np.asarray(x, dtype=float)
    x = np.unique(x[np.isfinite(x)])
    if x.size == 0:
        return None
    if x.size == 1:
        pad = 0.05 * max(abs(x[0]), 1.0)
    else:
        pad = 0.5 * float(np.median(np.diff(x)))
    return float(x[0] - pad), float(x[-1] + pad)


def pad_range(start, stop, step):
    """(start, stop) widened by half a step at both ends; keeps the direction."""
    s = 1.0 if stop >= start else -1.0
    return start - s * 0.5 * abs(step), stop + s * 0.5 * abs(step)


def auto_ylim(y, err, log=False):
    """Range covering every point and its error bar (None if there is nothing to show)."""
    y = np.asarray(y, dtype=float)
    e = np.nan_to_num(np.asarray(err, dtype=float), nan=0.0)
    ok = np.isfinite(y)
    if not ok.any():
        return None
    y, e = y[ok], np.abs(e[ok])
    if log:
        pos = y > 0
        if not pos.any():
            return None
        low = y[pos] - e[pos]
        low = np.where(low > 0, low, 0.5 * y[pos])
        return float(np.min(low)) / 1.5, float(np.max(y[pos] + e[pos])) * 1.5
    lo, hi = float(np.min(y - e)), float(np.max(y + e))
    if lo >= 0:
        lo = 0.0
    span = hi - lo
    if span <= 0:
        span = abs(hi) if hi != 0 else 1.0
    pad = 0.05 * span
    return (lo - pad if lo < 0 else lo), hi + pad


def _box_text(v):
    return f"{v:.4g}"


def _set_box(fig, name, value):
    """Show a new limit in a range box without triggering its callback."""
    box = getattr(fig, '_asyura_boxes', {}).get(name)
    if box is None:
        return
    text = _box_text(value)
    box.eventson = False
    try:
        box.set_val(text)
    finally:
        box.eventson = True
    fig._asyura_auto_text[name] = text


def _range_boxes(fig, xlim, ylim, with_x=True):
    boxes = {}
    if with_x:
        boxes['xmin'] = TextBox(fig.add_axes([0.3, 0.02, 0.08, 0.05]), 'xMin:', initial=_box_text(xlim[0]))
        boxes['xmax'] = TextBox(fig.add_axes([0.82, 0.02, 0.08, 0.05]), 'xMax:', initial=_box_text(xlim[1]))
    boxes['ymin'] = TextBox(fig.add_axes([0.1, 0.2, 0.08, 0.05]), 'yMin:', initial=_box_text(ylim[0]))
    boxes['ymax'] = TextBox(fig.add_axes([0.1, 0.83, 0.08, 0.05]), 'yMax:', initial=_box_text(ylim[1]))
    fig._asyura_boxes = boxes
    fig._asyura_auto_text = {k: b.text for k, b in boxes.items()}

    def submit(_text):
        ax = getattr(fig, '_asyura_ax', None)
        if ax is None:
            return
        try:
            if with_x:
                ax.set_xlim(float(boxes['xmin'].text), float(boxes['xmax'].text))
            ax.set_ylim(float(boxes['ymin'].text), float(boxes['ymax'].text))
        except ValueError:
            return
        if any(boxes[k].text != fig._asyura_auto_text.get(k) for k in ('ymin', 'ymax')):
            fig._asyura_fixed_y = True      # the user chose the y range
        fig.canvas.draw_idle()

    for box in boxes.values():
        box.on_submit(submit)
    return boxes


def main_axes(fig):
    """The data axes of a cut window (not one of its text boxes)."""
    ax = getattr(fig, '_asyura_ax', None)
    return ax if ax is not None else fig.gca()


def new_cut_figure(state, fig_key, x, y, err, *, xlabel, label, mode='sc',
                   xlim=(None, None), ylim=(None, None), log=False, grid=False,
                   x_boxes=True, xticks=None):
    """Open a new 1D cut window and store its number in ``state[fig_key]``.

    xlim / ylim : user limits from the main window; None entries are automatic.
    xlim may also be a fixed (start, stop) pair, e.g. the ends of an oblique cut.
    """
    ax_x = auto_xlim(x) or (0.0, 1.0)
    xlo = ax_x[0] if xlim[0] is None else float(xlim[0])
    xhi = ax_x[1] if xlim[1] is None else float(xlim[1])
    ay = auto_ylim(y, err, log) or (0.0, 1.0)
    ylo = ay[0] if ylim[0] is None else float(ylim[0])
    yhi = ay[1] if ylim[1] is None else float(ylim[1])
    if log and ylo <= 0:
        ylo = ay[0] if ay[0] > 0 else yhi / 1e3

    fig = plt.figure()
    _range_boxes(fig, (xlo, xhi), (ylo, yhi), with_x=x_boxes)
    state[fig_key] = fig.number
    fig.subplots_adjust(left=0.30, bottom=0.2)
    ax = fig.add_subplot(111)
    fig._asyura_ax = ax
    fig._asyura_fixed_y = ylim[0] is not None or ylim[1] is not None

    ax.set_xlabel(xlabel)
    ax.set_ylabel(intensity_label(state, mode))
    if xticks is not None:
        ax.set_xticks(xticks[0])
        ax.set_xticklabels(xticks[1])
    ax.errorbar(x, y, yerr=err, label=label, **POINT_STYLE)
    ax.grid(bool(grid))
    if log:
        ax.set_yscale('log')
    ax.legend()
    ax.set_xlim(xlo, xhi)
    ax.set_ylim(ylo, yhi)
    plt.show()
    return fig, ax


def overlay_cut(state, fig_key, x, y, err, *, label, log=False):
    """Add a curve to an open cut window and widen its y range if needed."""
    fig = plt.figure(state[fig_key])
    ax = main_axes(fig)
    ax.errorbar(x, y, yerr=err, label=label, **POINT_STYLE)
    if log:
        ax.set_yscale('log')
    if not getattr(fig, '_asyura_fixed_y', False):
        lim = auto_ylim(y, err, ax.get_yscale() == 'log')
        if lim is not None:
            lo, hi = ax.get_ylim()
            lo, hi = min(lo, lim[0]), max(hi, lim[1])
            ax.set_ylim(lo, hi)
            _set_box(fig, 'ymin', lo)
            _set_box(fig, 'ymax', hi)
    ax.legend()
    fig.canvas.draw_idle()
    return fig, ax
