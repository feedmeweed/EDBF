"""The window's parts: help tooltips, the slider, and setting's row."""

import tkinter as tk
from tkinter import ttk

from ini_io import fmt_value, parse_number
from knobs import STEPS, pos_of, value_of

# --- drag rules ---
# Drag precision per held modifier: 
#   shift 0.n        ctrl+shift 0.0n        alt+shift 0.00n
#   ctrl / alt       quiet fine tune, no snapping
DRAG_PRECISION = {
    (False, False, False): (1.0, 0),     # follow the pointer exactly
    (False, False, True): (0.1, 1),      # shift: 0.n
    (True, False, False): (0.1, 0),      # ctrl: fine tune
    (True, False, True): (0.01, 2),      # ctrl+shift: 0.0n
    (False, True, False): (0.01, 0),     # alt: finer tune
    (False, True, True): (0.001, 3),     # alt+shift: 0.00n
}

SHIFT_MASK, CTRL_MASK, ALT_MASK = 0x1, 0x4, 0x8   # X11 modifier bits


def drag_precision(state):
    """(pointer multiplier, decimals) for one X event state mask."""
    return DRAG_PRECISION[(bool(state & CTRL_MASK), bool(state & ALT_MASK),
                           bool(state & SHIFT_MASK))]


# --- palette ---

BG, FIELD, BORDER = "#202a32", "#182128", "#3b4b57"
INK, MUTED, ACCENT = "#eef3f6", "#b2c3cf", "#f0bf79"


class Tooltip:
    """One non-focusing help window shared by all settings."""

    DELAY_MS = 450

    def __init__(self, root):
        self.root = root
        self.window = None
        self.job = None
        root.bind("<Escape>", self.hide, add="+")
        root.bind("<Unmap>", self._unmap, add="+")

    def bind(self, widget, title, description, key=""):
        def enter(event):
            self.hide()
            if not (event.state & 0x1f00):  # Leave sliders unobstructed during a drag.
                self.job = self.root.after(
                    self.DELAY_MS, self._show, widget, title, description, key, False)

        def keyboard(_event):
            self.hide()
            self._show(widget, title, description, key, True)
            return "break"

        widget.bind("<Enter>", enter, add="+")
        widget.bind("<F1>", keyboard, add="+")
        for event in ("<Leave>", "<ButtonPress>", "<FocusOut>"):
            widget.bind(event, self.hide, add="+")

    def _unmap(self, event):
        if event.widget is self.root:
            self.hide()

    def _show(self, widget, title, description, key, keyboard):
        self.job = None
        if not widget.winfo_viewable():
            return
        if keyboard:
            x = widget.winfo_rootx()
            y = widget.winfo_rooty() + widget.winfo_height()
        else:
            x, y = self.root.winfo_pointerxy()
            if self.root.winfo_containing(x, y) != widget:
                return

        # No outline on the tip either: the old 1px #647888 frame was the window
        # colour showing through a padded box.
        tip = self.window = tk.Toplevel(self.root, takefocus=False)
        tip.withdraw()
        tip.overrideredirect(True)
        tip.transient(self.root)
        tip.configure(background=BG, borderwidth=0, highlightthickness=0)
        box = ttk.Frame(tip, padding=(12, 9))
        box.pack()
        ttk.Label(box, text=title, style="TipTitle.TLabel").pack(anchor="w")
        text = description() if callable(description) else description
        ttk.Label(box, text=text, wraplength=360, justify="left").pack(
            anchor="w", pady=(3, 0))
        if key:
            ttk.Label(box, text=key, style="Muted.TLabel").pack(anchor="w", pady=(5, 0))
        tip.update_idletasks()
        width, height = tip.winfo_reqwidth(), tip.winfo_reqheight()
        screen_w, screen_h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        left = x + 12
        # Keep help inside the editor when there is room on the other side.
        if (left + width > self.root.winfo_rootx() + self.root.winfo_width()
                and x - width - 12 >= self.root.winfo_rootx()):
            left = x - width - 12
        left = max(0, min(left, screen_w - width))
        top = y + 18 if y + 18 + height <= screen_h else max(0, y - height - 8)
        tip.geometry(f"+{left}+{top}")
        tip.deiconify()
        tip.lift()

    def hide(self, _event=None):
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None
        if self.window is not None:
            self.window.destroy()
            self.window = None


class Slider(tk.Canvas):
    HEIGHT = 18
    TROUGH_H = 6
    HANDLE_W = 8

    def __init__(self, parent, command):
        super().__init__(parent, height=self.HEIGHT, background=BG,
                         borderwidth=0, highlightthickness=0, takefocus=True)
        self.command = command      # (position, decimals) -> position to show
        self.pos = 0.0
        self.drag = None            # (press x, press pos, multiplier, decimals)
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Configure>", lambda _event: self._draw())
        for key in ("<Left>", "<Right>", "<Up>", "<Down>",
                    "<Shift-Left>", "<Shift-Right>", "<Shift-Up>", "<Shift-Down>"):
            self.bind(key, self._arrow)

    # -- geometry
    def _span(self):
        """Pixels the handle centre travels, keeping the handle in the trough."""
        return max(1, self.winfo_width() - self.HANDLE_W)

    def _pos_at(self, x):
        return max(0.0, min(1.0, (x - self.HANDLE_W / 2.0) / self._span())) * STEPS

    def set_pos(self, pos):
        self.pos = max(0.0, min(float(STEPS), float(pos)))
        self._draw()

    def _emit(self, pos, decimals):
        """Hand a position to the owner, then sit on the position it accepted."""
        pos = max(0.0, min(float(STEPS), float(pos)))
        self.set_pos(self.command(pos, decimals))
        return self.pos

    def _draw(self):
        width = self.winfo_width()
        if width <= 1:              # not laid out yet
            return
        self.delete("all")
        top = (self.HEIGHT - self.TROUGH_H) // 2
        self.create_rectangle(0, top, width, top + self.TROUGH_H,
                              fill=FIELD, width=0)
        centre = self.HANDLE_W / 2.0 + (self.pos / STEPS) * self._span()
        half = self.HANDLE_W / 2.0
        self.create_rectangle(centre - half, 2, centre + half, self.HEIGHT - 2,
                              fill=INK, width=0)

    # -- pointer
    def _press(self, event):
        self.focus_set()
        multiplier, decimals = drag_precision(event.state)
        landed = self._emit(self._pos_at(event.x), decimals)
        self.drag = (event.x, landed, multiplier, decimals)
        return "break"

    def _motion(self, event):
        if self.drag is None:
            return "break"
        multiplier, decimals = drag_precision(event.state)
        press_x, press_pos, was_multiplier, was_decimals = self.drag
        if (multiplier, decimals) != (was_multiplier, was_decimals):
            # Precision picked up mid-drag: re-anchor so the handle cannot jump.
            press_x, press_pos = event.x, self.pos
        self.drag = (press_x, press_pos, multiplier, decimals)
        # Pixels convert to positions before the multiplier slows them down, so a
        # plain drag keeps the pointer on the same spot of the range it started
        # from while ctrl/alt make the same travel cover a tenth/hundredth of it.
        travel = (event.x - press_x) * (STEPS / self._span()) * multiplier
        self._emit(press_pos + travel, decimals)
        return "break"

    def _release(self, _event):
        self.drag = None
        return "break"

    # -- keyboard
    def _arrow(self, event):
        step = STEPS // (10 if event.state & SHIFT_MASK else 100)
        back = event.keysym in ("Left", "Down")
        self._emit(self.pos - step if back else self.pos + step, 0)
        return "break"


class Row:
    """Parameter widgets. Keeps scale/entry/checkbutton in sync."""
    def __init__(self, app, parent, knob):
        self.app = app
        self.knob = knob
        self.frame = ttk.Frame(parent)
        self.frame.pack(fill="x", pady=5)

        name = ttk.Label(self.frame, text=knob.label, anchor="w")
        name.grid(row=0, column=0, sticky="w")
        # Size labels to fit the longest setting on this page at the current DPI.
        self.frame.columnconfigure(0, minsize=parent.label_width)

        if knob.kind == "bool":
            self.var = tk.IntVar(value=1 if knob.default >= 0.5 else 0)
        self.text = tk.StringVar(value=fmt_value(knob.kind, knob.default))
        self._busy = False

        if knob.kind == "bool":
            self.ctl = ttk.Checkbutton(self.frame, variable=self.var,
                                       command=self._from_check)
            self.ctl.grid(row=0, column=1, sticky="w")
        elif knob.choices:
            labels = [f"{i} · {name}" for i, name in enumerate(knob.choices)]
            self.ctl = ttk.Combobox(self.frame, values=labels, state="readonly",
                                    height=len(labels), width=max(map(len, labels)))
            self.ctl.bind("<<ComboboxSelected>>", self._from_choice)
            self.ctl.grid(row=0, column=1, columnspan=2, sticky="ew", padx=4)
        else:
            self.ctl = Slider(self.frame, command=self._from_scale)
            self.ctl.grid(row=0, column=1, sticky="ew", padx=4)
        self.frame.columnconfigure(1, weight=1)

        controls = [self.ctl]
        if knob.choices:
            self.entry = self.ctl
        else:
            self.entry = ttk.Entry(self.frame, textvariable=self.text, width=11,
                                   justify="right")
            self.entry.grid(row=0, column=2, sticky="e", padx=4)
            self.entry.bind("<Return>", self._from_entry)
            self.entry.bind("<FocusOut>", self._from_entry)
            controls.append(self.entry)

        self.reset = ttk.Button(self.frame, text="Reset", width=5,
                                command=self._reset)
        self.reset.grid(row=0, column=3, sticky="e")

        for widget in (self.frame, name, *controls):
            app.tooltip.bind(widget, knob.label, lambda: app.knob_help(knob), knob.key)
        default = fmt_value(knob.kind, knob.default)
        app.tooltip.bind(self.reset, knob.label,
                         f"Restore the body’s saved value."
                         f"The built-in default is {default}.", knob.key)
        for widget in (*controls, self.reset):
            widget.bind("<FocusIn>", app.reveal_row, add="+")

        self.set_value(knob.default)

    def set_value(self, value):
        """Push a value into the widgets without triggering a write."""
        self._busy = True
        try:
            if self.knob.kind == "bool":
                self.var.set(1 if value >= 0.5 else 0)
            elif self.knob.choices:
                choice = int(value)
                if choice == value and 0 <= choice < len(self.knob.choices):
                    self.ctl.current(choice)
                else:
                    self.ctl.set(f"Custom ({value:g})")
            else:
                self.ctl.set_pos(pos_of(self.knob, value))
            self.text.set(fmt_value(self.knob.kind, value))
        finally:
            self._busy = False

    def _from_scale(self, pos, decimals):
        """Slider moved: commit the value and say where the handle should sit."""
        v = value_of(self.knob, pos)
        if decimals:
            v = min(self.knob.hi, max(self.knob.lo, round(v, decimals)))
        self._busy = True
        try:
            self.text.set(fmt_value(self.knob.kind, v))
        finally:
            self._busy = False
        self.app.commit(self.knob.key, v)
        return pos_of(self.knob, v)

    def _from_check(self):
        if self._busy:
            return
        v = 1.0 if self.var.get() >= 0.5 else 0.0
        self.text.set(fmt_value(self.knob.kind, v))
        self.app.commit(self.knob.key, v)

    def _from_choice(self, _event):
        value = self.ctl.current()
        if value >= 0 and not self._busy:
            self.text.set(str(value))
            self.app.commit(self.knob.key, value)

    def _from_entry(self, _event=None):
        if self._busy:
            return
        raw = self.text.get().strip()
        current = self.app.values.get(self.knob.key, self.knob.default)
        if raw == fmt_value(self.knob.kind, current):
            return  # An untouched field may display a rounded value.
        try:
            value = parse_number(raw)
        except ValueError:
            self.set_value(current)
            self.app.status.configure(text="Enter a finite number for " + self.knob.label)
            return
        if self.knob.kind in ("i", "bool"):
            value = min(self.knob.hi, max(self.knob.lo, round(value)))
        self.set_value(value)
        if value != current:
            self.app.commit(self.knob.key, value)

    def set_inherited(self, flag):
        """Dim a value this file does not state itself."""
        self.inherited = flag
        style = "TCombobox" if self.knob.choices else "TEntry"
        self.entry.configure(style="Inherited." + style if flag else style)
        if isinstance(self.ctl, ttk.Checkbutton):
            self.ctl.configure(style="Inherited.TCheckbutton" if flag else "TCheckbutton")

    def _reset(self):
        self.app.reset_knob(self.knob.key)


