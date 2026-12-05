"""Text boxes for the axis-range entries in the plot windows.

matplotlib's ``TextBox`` has no text selection: Ctrl+A, mouse drag and
double click do nothing, so a value can only be replaced by deleting it
character by character.  ``SelectableTextBox`` adds

* Ctrl+A (Cmd+A on macOS) and double click: select all,
* mouse drag: select a range,
* typing, Backspace or Delete with a selection: replace / delete it,
* Ctrl+C, Ctrl+X, Ctrl+V: copy, cut and paste via the clipboard.

It is a drop-in replacement for ``matplotlib.widgets.TextBox``.
"""

from matplotlib.patches import Rectangle
from matplotlib.widgets import TextBox

_SELECT_ALL = {"ctrl+a", "cmd+a", "super+a"}
_COPY = {"ctrl+c", "cmd+c", "super+c"}
_CUT = {"ctrl+x", "cmd+x", "super+x"}
_PASTE = {"ctrl+v", "cmd+v", "super+v"}

_fallback_clipboard = [""]


class SelectableTextBox(TextBox):
    """``TextBox`` with select-all, drag selection and clipboard support."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._sel = None            # (start, end) with start < end, or None
        self._anchor = None         # index where a mouse drag started
        self._highlight = Rectangle(
            (0, 0), 0, 0, transform=self.ax.transAxes,
            facecolor="#3399ff", alpha=0.35, edgecolor="none",
            visible=False, zorder=0.5)
        self.ax.add_artist(self._highlight)
        # Connected after TextBox's own handlers, so they run after them.
        self.connect_event("button_press_event", self._sel_press)
        self.connect_event("motion_notify_event", self._sel_motion)
        self.connect_event("button_release_event", self._sel_release)

    # ---- geometry -------------------------------------------------------
    def _x_at(self, index):
        """Display x coordinate of the gap before character ``index``."""
        text = self.text_disp.get_text()
        bb = self.text_disp.get_window_extent()
        if index <= 0 or not text:
            return bb.x0
        if index >= len(text):
            return bb.x1
        self.text_disp.set_text(text[:index])
        width = self.text_disp.get_window_extent().width
        self.text_disp.set_text(text)
        return bb.x0 + width

    def _index_at(self, x):
        """Character gap nearest to display coordinate ``x``."""
        text = self.text_disp.get_text()
        xs = [self._x_at(i) for i in range(len(text) + 1)]
        return min(range(len(xs)), key=lambda i: abs(xs[i] - x))

    # ---- selection ------------------------------------------------------
    def _set_sel(self, start, end):
        start, end = sorted((max(0, start), min(len(self.text), end)))
        self._sel = (start, end) if end > start else None

    def _clear_sel(self):
        self._sel = None
        self._highlight.set_visible(False)

    def _update_highlight(self):
        if self._sel is None or not self.capturekeystrokes:
            self._highlight.set_visible(False)
            return
        try:
            start, end = self._sel
            bb = self.text_disp.get_window_extent()
            # Stored in axes coordinates so that it scales with the figure
            # (e.g. when saved at another dpi).
            inv = self.ax.transAxes.inverted()
            (x0, y0), (x1, y1) = inv.transform(
                [(self._x_at(start), bb.y0), (self._x_at(end), bb.y1)])
            self._highlight.set_bounds(x0, y0, x1 - x0, y1 - y0)
            self._highlight.set_visible(True)
        except Exception:
            self._highlight.set_visible(False)

    def _delete_sel(self):
        start, end = self._sel
        text = self.text
        self.text_disp.set_text(text[:start] + text[end:])
        self.cursor_index = start
        self._clear_sel()

    def _rendercursor(self):
        self._update_highlight()
        super()._rendercursor()

    def _changed(self):
        self._rendercursor()
        if self.eventson:
            self._observers.process("change", self.text)

    # ---- clipboard ------------------------------------------------------
    def _tk_widget(self):
        try:
            return self.ax.figure.canvas.get_tk_widget()
        except Exception:
            return None

    def _copy(self):
        if self._sel is None:
            return
        start, end = self._sel
        value = self.text[start:end]
        _fallback_clipboard[0] = value
        widget = self._tk_widget()
        if widget is not None:
            try:
                widget.clipboard_clear()
                widget.clipboard_append(value)
            except Exception:
                pass

    def _paste_text(self):
        widget = self._tk_widget()
        if widget is not None:
            try:
                return widget.clipboard_get()
            except Exception:
                pass
        return _fallback_clipboard[0]

    # ---- events ---------------------------------------------------------
    def _keypress(self, event):
        if self.ignore(event) or not self.capturekeystrokes:
            return
        key = event.key
        if key is None:
            return
        combo = key.lower()
        if combo in _SELECT_ALL:
            self._set_sel(0, len(self.text))
            self.cursor_index = len(self.text)
            self._rendercursor()
            return
        if combo in _COPY:
            self._copy()
            return
        if combo in _CUT:
            if self._sel is not None:
                self._copy()
                self._delete_sel()
                self._changed()
            return
        if combo in _PASTE:
            paste = " ".join(str(self._paste_text()).split())
            if self._sel is not None:
                self._delete_sel()
            text = self.text
            i = self.cursor_index
            self.text_disp.set_text(text[:i] + paste + text[i:])
            self.cursor_index = i + len(paste)
            self._changed()
            return
        if self._sel is not None:
            start, end = self._sel
            if key in ("backspace", "delete"):
                self._delete_sel()
                self._changed()
                return
            if len(key) == 1:
                self._delete_sel()      # then TextBox inserts the character
            elif key in ("left", "home"):
                self._clear_sel()
                self.cursor_index = 0 if key == "home" else start
                self._rendercursor()
                return
            elif key in ("right", "end"):
                self._clear_sel()
                self.cursor_index = len(self.text) if key == "end" else end
                self._rendercursor()
                return
            else:
                self._clear_sel()
        super()._keypress(event)

    def _sel_press(self, event):
        if self.ignore(event) or event.button != 1:
            return
        if not self.ax.contains(event)[0] or not self.capturekeystrokes:
            self._anchor = None
            self._clear_sel()
            return
        if getattr(event, "dblclick", False):
            self._anchor = None
            self._set_sel(0, len(self.text))
            self.cursor_index = len(self.text)
        else:
            self._clear_sel()
            self.cursor_index = self._index_at(event.x)
            self._anchor = self.cursor_index
        self._rendercursor()

    def _sel_motion(self, event):
        if self._anchor is None or event.x is None or self.ignore(event):
            return
        index = self._index_at(event.x)
        if index == self.cursor_index:
            return
        self.cursor_index = index
        self._set_sel(self._anchor, index)
        self._rendercursor()

    def _sel_release(self, event):
        self._anchor = None

    def set_val(self, val):
        self._clear_sel()
        super().set_val(val)

    def stop_typing(self):
        self._anchor = None
        self._clear_sel()
        super().stop_typing()
