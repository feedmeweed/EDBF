"""The window: one setting row per knob, wired to one INI file.

It owns no parsing rules (ini_io), no drawing rules (widgets) and no catalogue
(knobs); it decides which file is open, when a value is written, and what the
status line says.
"""

import math
import os
import time
from pathlib import Path
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

from knobs import KNOBS, KNOBS_BY_KEY, ENV_KNOBS, LIVE, RELAUNCH, ENVONLY
from ini_io import (parse_values, apply_values, remove_keys, write_ini, fmt_value, 
    read_snapshot, file_stamp, parse_number, remember_body_defaults)
from widgets import Tooltip, Row, BG, FIELD, BORDER, INK, MUTED, ACCENT


STAR_KEY = "EDPROBE_DISC_PHOTOSPHERE"
CONDITION_KEY = "EDPROBE_DISC_CONDITION_MODEL"


class Tuner:
    WRITE_DELAY_MS = 120     # coalesce drags into ~8 writes/sec, not hundreds
    POLL_MS = 1000           # same cadence the DLL polls at
    MAX_RETRIES = 5          # then stop, keep the edits pending, and say so

    def __init__(self, root, ini_path, profiles=None, base_path=None):
        self.root = root
        self.profiles = list(profiles) if profiles else [(Path(ini_path).stem, Path(ini_path))]
        self.base_path = Path(base_path) if base_path else None
        if self.base_path is None and Path(ini_path).parent.name == "real_bodies":
            self.base_path = Path(ini_path).parent.parent / "edbf_disc.ini"
        # The shared preset belongs in the same dropdown, but it is not a body,
        # so it goes first. The window opens on whatever was asked for.
        if self.base_path and self.base_path.is_file():
            known = {Path(p).resolve() for _label, p in self.profiles}
            if self.base_path.resolve() not in known:
                self.profiles.insert(0, ("Shared preset", self.base_path))
        self.active = 0
        wanted = Path(ini_path).resolve()
        for index, (_label, candidate) in enumerate(self.profiles):
            if Path(candidate).resolve() == wanted:
                self.active = index
                break
        self.ini_path = str(self.profiles[self.active][1])
        self.values = {}
        self.preset_values = {}
        self.preset_stamp = None
        self.body_defaults = None
        self.local_keys = set()
        self.pending = {}
        self.deletes = set()
        self.rows = {}
        self.writes = 0
        self.retries = 0
        self.last_write = None
        self.stamp = None
        self._job = None

        root.title("EDBF TUNER")
        root.geometry("840x640")
        root.minsize(630, 400)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.tooltip = Tooltip(root)

        self._build()
        self.reload(initial=True)
        self._describe()
        self.root.after(self.POLL_MS, self._poll)

    # -- layout
    def _build(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        bg, field, border = BG, FIELD, BORDER
        ink, muted, accent = INK, MUTED, ACCENT
        style.configure(".", background=bg, foreground=ink, fieldbackground=field,
                        bordercolor=bg, lightcolor=bg, darkcolor=bg,
                        troughcolor=field, focuscolor=accent,
                        borderwidth=0, relief="flat")
        style.configure("TButton", background=field, padding=(9, 5),
                        bordercolor=field, lightcolor=field, darkcolor=field)
        style.map("TButton", background=[("pressed", bg), ("active", border)])
        style.map("TCheckbutton", background=[("active", bg)],
                  indicatorbackground=[("selected", accent), ("!selected", field)],
                  bordercolor=[("selected", accent), ("!selected", field)],
                  lightcolor=[("selected", accent), ("!selected", field)],
                  darkcolor=[("selected", accent), ("!selected", field)])
        style.configure("TEntry", padding=6, insertcolor=ink, borderwidth=0,
                        fieldbackground=field, bordercolor=field,
                        lightcolor=field, darkcolor=field)
        style.configure("Treeview", background=field, rowheight=32, borderwidth=0,
                        relief="flat", indent=0, bordercolor=field,
                        lightcolor=field, darkcolor=field)
        style.map("Treeview", background=[("selected", "#38505e")],
                  foreground=[("selected", "#ffffff")])
        style.configure("TScrollbar", background="#2b3a45", troughcolor=bg,
                        bordercolor=bg, lightcolor=bg, darkcolor=bg,
                        arrowcolor=muted, borderwidth=0, relief="flat",
                        gripcount=0)
        style.map("TScrollbar", background=[("active", border)])
        self.title_font = tkfont.nametofont("TkHeadingFont").copy()
        self.title_font.configure(size=15, weight="bold")
        style.configure("Title.TLabel", font=self.title_font)
        style.configure("TipTitle.TLabel", font="TkHeadingFont", foreground=accent)
        style.configure("Muted.TLabel", foreground=muted)
        # A value the file does not state: shown for reference, comes from below.
        style.configure("Inherited.TEntry", foreground=muted, insertcolor=ink)
        style.configure("Inherited.TCheckbutton", foreground=muted)
        style.map("Inherited.TCombobox", foreground=[("readonly", muted)])
        style.configure("TCombobox", padding=(8, 4), arrowcolor=accent,
                        fieldbackground=field, background=field, foreground=ink,
                        selectbackground="#38505e", selectforeground="#ffffff",
                        borderwidth=0, bordercolor=field, lightcolor=field,
                        darkcolor=field)
        style.map("TCombobox", fieldbackground=[("readonly", field)],
                  foreground=[("readonly", ink)],
                  arrowcolor=[("active", "#ffe0aa"), ("pressed", "#ffe0aa")],
                  background=[("active", field)])
        self.root.option_add("*TCombobox*Listbox.background", field)
        self.root.option_add("*TCombobox*Listbox.foreground", ink)
        self.root.option_add("*TCombobox*Listbox.selectBackground", "#38505e")
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.borderWidth", "0")

        self.root.configure(background=bg)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)
        bar = ttk.Frame(self.root, padding=(16, 12))
        bar.grid(row=0, column=0, sticky="ew")
        bar.columnconfigure(0, weight=1)
        ttk.Label(bar, text="EDBF TUNER", style="Title.TLabel").grid(
            row=0, column=0, sticky="w")
        self.combo = ttk.Combobox(bar, state="readonly", width=26)
        self.combo.grid(row=0, column=1, sticky="e", padx=(0, 10))
        self.combo.bind("<<ComboboxSelected>>", self._select_file)
        self.tooltip.bind(self.combo, "File being edited",
                          "Every body file is laid over the shared preset. "
                          "Switching repoints these same controls at another file.")
        self.star_var = tk.IntVar()
        self.star = ttk.Checkbutton(bar, text="Star", variable=self.star_var,
                                    command=lambda: self.commit(STAR_KEY, self.star_var.get()))
        self.star.grid(row=0, column=2, sticky="w", padx=(0, 10))
        self.star.bind("<Button-3>", lambda _: self.reset_knob(STAR_KEY))
        self.star.bind("<BackSpace>", lambda _: self.reset_knob(STAR_KEY))
        self.tooltip.bind(self.star, "Star", KNOBS_BY_KEY[STAR_KEY].hint +
                          " Right-click or press Backspace to restore its preset value.")
        ttk.Button(bar, text="Reload file", command=self.reload).grid(
            row=0, column=3, padx=(0, 6))
        reset_all = ttk.Button(bar, text="Reset all", command=self._reset_all)
        reset_all.grid(row=0, column=4)
        self.tooltip.bind(reset_all, "Reset all settings",
                          "Restore this body’s saved preset or the built-in defaults for the shared preset.")
        self.filename = ttk.Label(bar, style="Muted.TLabel")
        self.filename.grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        if self.base_path:
            seed = ttk.Button(bar, text="Copy preset", command=self._seed_from_base)
            seed.grid(row=1, column=4, sticky="e", pady=(4, 0))
            self.tooltip.bind(seed, "Copy preset",
                              "Write the shared preset's values into the file shown here.")
        self.files = []
        self._fill_files()
        self._update_file_label()

        main = ttk.Frame(self.root)
        main.grid(row=2, column=0, sticky="nsew")
        main.rowconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)
        rail = ttk.Frame(main)
        rail.grid(row=0, column=0, sticky="ns")
        rail.rowconfigure(0, weight=1)
        self.nav = ttk.Treeview(rail, show="tree", selectmode="browse", takefocus=True)
        self.nav.column("#0", width=158, minwidth=120, stretch=False)
        self.nav.grid(row=0, column=0, sticky="ns")
        nav_scroll = ttk.Scrollbar(rail, orient="vertical", command=self.nav.yview)
        nav_scroll.grid(row=0, column=1, sticky="ns")
        self.nav.configure(yscrollcommand=lambda a, b: self._sync_scrollbar(nav_scroll, a, b))

        panel = ttk.Frame(main, padding=(16, 12))
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(3, weight=1)
        self.group_title = ttk.Label(panel, style="Title.TLabel")
        self.group_title.grid(row=0, column=0, sticky="w")
        self.apply_info = ttk.Label(panel, style="Muted.TLabel")
        self.apply_info.grid(row=1, column=0, sticky="w", pady=(3, 10))
        self.canvas = tk.Canvas(panel, background=bg, highlightthickness=0, borderwidth=0,
                                width=1, height=1, yscrollincrement=18)
        self.canvas.grid(row=3, column=0, sticky="nsew", pady=(6, 0))
        scroll = ttk.Scrollbar(panel, orient="vertical", command=self._yview)
        scroll.grid(row=3, column=1, sticky="ns", pady=(6, 0))
        self.canvas.configure(yscrollcommand=lambda a, b: self._sync_scrollbar(scroll, a, b))
        self.body = ttk.Frame(self.canvas)
        window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfigure(window, width=e.width))
        self.body.bind("<Configure>", lambda _: self.canvas.configure(
            scrollregion=self.canvas.bbox("all")))

        groups = {}
        for knob in KNOBS:
            if knob.key != STAR_KEY:
                groups.setdefault(knob.group, []).append(knob)
        self.pages = {}
        self.sections = {}
        font = tkfont.nametofont("TkDefaultFont")
        for group, knobs in groups.items():
            page = self._add_page(group, knobs[0].section)
            page.label_width = max(font.measure(knob.label) for knob in knobs) + 10
            for knob in knobs:
                self.rows[knob.key] = Row(self, page, knob)

        env_page = self._add_page("Environment", ENVONLY)
        env_page.columnconfigure(1, weight=1)
        for index, (key, default, hint) in enumerate(ENV_KNOBS):
            label = ttk.Label(env_page, text=key)
            label.grid(row=index, column=0, sticky="nw", padx=(0, 12), pady=6)
            value = os.environ.get(key) or default or "Unset"
            shown = ttk.Label(env_page, text=value, wraplength=230, style="Muted.TLabel")
            shown.grid(row=index, column=1, sticky="w")
            for widget in (label, shown):
                self.tooltip.bind(widget, key, hint)

        self.active_group = None
        self.nav.bind("<<TreeviewSelect>>", self._select_page)
        first = self.nav.get_children()[0]
        self.nav.selection_set(first)
        self.nav.focus(first)
        self._select_page()
        for event in ("<Button-4>", "<Button-5>", "<MouseWheel>"):
            self.root.bind(event, self._scroll, add="+")

        foot = ttk.Frame(self.root, padding=(16, 7))
        foot.grid(row=4, column=0, sticky="ew")
        foot.columnconfigure(0, weight=1)
        self.status = ttk.Label(foot, text="Ready", width=1, anchor="w")
        self.status.grid(row=0, column=0, sticky="ew")
        self.count_lbl = ttk.Label(foot, style="Muted.TLabel")
        self.count_lbl.grid(row=0, column=1, padx=(8, 0))

    def _add_page(self, group, section):
        self.nav.insert("", "end", iid=group, text=group)
        self.sections[group] = section
        page = self.pages[group] = ttk.Frame(self.body)
        return page

    @staticmethod
    def _sync_scrollbar(scroll, first, last):
        scroll.set(first, last)
        if float(first) <= 0 and float(last) >= 1:
            scroll.grid_remove()
        else:
            scroll.grid()

    def _select_page(self, _event=None):
        selection = self.nav.selection()
        if not selection or selection[0] == self.active_group:
            return
        self.tooltip.hide()
        if self.active_group is not None:
            focused = self.root.focus_get()
            if focused and str(focused).startswith(str(self.pages[self.active_group]) + "."):
                self.nav.focus_set()
            self.pages[self.active_group].pack_forget()
        group = self.active_group = selection[0]
        self.group_title.configure(text=group)
        self._update_apply_info()
        self.pages[group].pack(fill="x")
        self.canvas.yview_moveto(0)

    def reveal_row(self, event):
        # Keep keyboard navigation usable in shorter windows.
        y = event.widget.winfo_rooty() - self.canvas.winfo_rooty()
        height = event.widget.winfo_height()
        bottom = self.canvas.winfo_height()
        if y < 0:
            self._yview("scroll", math.floor(y / 18), "units")
        elif y + height > bottom:
            self._yview("scroll", math.ceil((y + height - bottom) / 18), "units")

    def _yview(self, *args):
        self.tooltip.hide()
        self.canvas.yview(*args)

    def _scroll(self, event):
        self.tooltip.hide()
        # The navigator has its own native wheel and scrollbar handling.
        if not str(event.widget).startswith(str(self.canvas)):
            return
        if getattr(event, "num", None) == 4 or event.delta > 0:
            self._yview("scroll", -3, "units")
        else:
            self._yview("scroll", 3, "units")

    # -- data
    def _default_value(self, knob):
        if (knob.key == "EDPROBE_DISC_EMISSION_GAIN" and self.values.get(CONDITION_KEY, 1) > 0.5
                and self.values.get(STAR_KEY, 0) <= 0.5):
            return 32
        return knob.default

    def _sync_values(self, disk):
        """Show the selected preset and its inherited values, preserving pending edits."""
        for knob in KNOBS:
            if knob.key in self.pending or knob.key in self.deletes:
                continue
            raw = disk.get(knob.key)
            inherited = raw is None
            if inherited:
                raw = self.preset_values.get(knob.key)
            value = parse_number(raw) if raw is not None else self._default_value(knob)
            if self.values.get(knob.key) != value:
                row = self.rows.get(knob.key)
                old = self.values.get(knob.key, knob.default)
                self.values[knob.key] = value
                if row is not None:
                    editing = (row.entry == self.root.focus_get() and
                               row.text.get() != fmt_value(knob.kind, old))
                    if not editing:
                        row.set_value(value)
            row = self.rows.get(knob.key)
            if row is not None:
                row.set_inherited(inherited)
        self.star_var.set(self.values.get(STAR_KEY, 0) > 0.5)
        self.star.configure(style="TCheckbutton" if STAR_KEY in disk else "Inherited.TCheckbutton")
        self.local_keys = KNOBS_BY_KEY.keys() & disk.keys()
        present = len(self.local_keys)
        if self._is_body():
            self.count_lbl.configure(
                text=f"{present}/{len(KNOBS)} here, {len(KNOBS) - present} from preset")
        else:
            self.count_lbl.configure(text=f"{present}/{len(KNOBS)} in file")
        self._update_apply_info()

    def _is_body(self):
        """True when the open file is one body's overlay, not the shared preset."""
        return bool(self.base_path) and Path(self.ini_path).resolve() != Path(self.base_path).resolve()

    def _shared_conditions(self):
        return (self.values.get(CONDITION_KEY, KNOBS_BY_KEY[CONDITION_KEY].default) > 0.5
                and self.values.get(STAR_KEY, 0) <= 0.5 and not self._is_body())

    def knob_help(self, knob):
        if knob.section != LIVE or knob.key in (STAR_KEY, CONDITION_KEY) or not self._shared_conditions():
            return knob.hint
        note = knob.condition_hint or "Generated bodies use the preset value when this feature is active."
        return f"{knob.hint}\n\n{note}"

    def _update_apply_info(self):
        section = self.sections[self.active_group]
        if section == LIVE and self.active_group != "Performance" and self._shared_conditions():
            text = "Generated discs choose their material. Hover or press F1 for details."
        else:
            text = {LIVE: "Preset edits reload in flight within about a second.",
                    RELAUNCH: "Restart Elite to apply changes.",
                    ENVONLY: "Read-only startup variables from the tuner’s environment."}[section]
        self.apply_info.configure(text=text)

    def _refresh_preset(self):
        """Cache the layer underneath, so an absent key can show what will apply."""
        if not self._is_body():
            self.preset_values = {}
            return
        try:
            text, self.preset_stamp = read_snapshot(self.base_path)
        except OSError:
            self.preset_stamp = None
            self.preset_values = {}
            return self.preset_values
        self.preset_values = parse_values(text)
        return self.preset_values

    def reload(self, initial=False):
        preset_keys = self._refresh_preset()
        try:
            text, self.stamp = read_snapshot(self.ini_path)
        except OSError as exc:
            self.status.configure(text=f"Could not read settings: {exc}")
            return
        if self._is_body() and self.body_defaults is None:
            try:
                self.body_defaults = parse_values(remember_body_defaults(self.ini_path, text), ())
            except OSError as exc:
                self.status.configure(text=f"Could not read or save body defaults: {exc}")
                self._sync_values(parse_values(text, preset_keys))
                return
        self._sync_values(parse_values(text, preset_keys))
        if not initial:
            self.status.configure(text="Reloaded from disk")

    def _fill_files(self):
        """Fill the dropdown, naming the folder when two files share a label."""
        counts = {}
        for label, _path in self.profiles:
            counts[label] = counts.get(label, 0) + 1
        self.files = [
            label if counts[label] == 1 else "%s [%s]" % (label, Path(path).stem)
            for label, path in self.profiles
        ]
        # Every name visible at once: the popup is as tall as the list, and the
        # field is as wide as the longest name.
        self.combo.configure(values=self.files, height=min(len(self.files), 32) or 1)
        widest = max((len(name) for name in self.files), default=12)
        self.combo.configure(width=min(46, max(24, widest + 2)))
        self.combo.current(self.active)

    def _describe(self):
        """Say which file is open and where its missing keys come from."""
        label = self.files[self.active] if self.files else Path(self.ini_path).stem
        is_body = bool(self.base_path) and Path(self.ini_path).resolve() != Path(self.base_path).resolve()
        if not is_body:
            text = "Editing " + label + " (the shared preset)"
        elif not self.local_keys:
            text = "Editing " + label + " - empty body file, use Copy preset to start from the shared values"
        else:
            text = "Editing " + label + " - keys absent here come from the shared preset"
        self.status.configure(text=text)

    def _update_file_label(self):
        path = Path(self.ini_path)
        self.filename.configure(text=str(Path(path.parent.name) / path.name))
        self.tooltip.bind(self.filename, "Configuration file", str(path))

    def _select_file(self, _event=None):
        """Point the shared knob set at another file."""
        index = self.combo.current()
        if index < 0 or index == self.active:
            return
        if not self._flush():
            self.combo.current(self.active)
            return
        self.body_defaults = None
        self.active = index
        self.ini_path = str(self.profiles[index][1])
        self.pending.clear()
        self.deletes.clear()
        self.stamp = None
        self._update_file_label()
        self.reload()
        self._describe()

    def _seed_from_base(self):
        """Copy the preset's values into the active body file."""
        if not self.base_path:
            return
        try:
            text, _preset_stamp = read_snapshot(self.base_path)
        except OSError as exc:
            self.status.configure(text=f"Could not read the preset: {exc}")
            return
        preset = parse_values(text)
        copied = 0
        for knob in KNOBS:
            raw = preset.get(knob.key)
            if raw is None:
                continue
            value = parse_number(raw)
            if value is None:
                continue
            row = self.rows.get(knob.key)
            if row is not None:
                row.set_value(value)
            self.commit(knob.key, value)
            copied += 1
        self.status.configure(text=f"Copied {copied} settings from the preset")

    def commit(self, key, value):
        self.deletes.discard(key)
        self.values[key] = value
        if key == STAR_KEY:
            self.star_var.set(value > 0.5)
        if key in (STAR_KEY, CONDITION_KEY):
            self._update_apply_info()
        self.pending[key] = fmt_value(KNOBS_BY_KEY[key].kind, value)
        self._schedule()

    def _schedule(self, delay=None):
        if self._job is None:
            self._job = self.root.after(delay or self.WRITE_DELAY_MS, self._flush)

    def _flush(self):
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None
        if not self.pending and not self.deletes:
            return True
        try:
            preset_keys = self._refresh_preset()
            text, stamp = read_snapshot(self.ini_path)
            if self._is_body() and self.body_defaults is None:
                self.body_defaults = parse_values(remember_body_defaults(self.ini_path, text), ())
            disk = parse_values(text, preset_keys)
            changes = {key: raw for key, raw in self.pending.items()
                       if key not in disk or parse_number(disk[key]) != parse_number(raw)}
            removals = {key for key in self.deletes if key in disk}
            if changes or removals:
                out = remove_keys(text, removals) if removals else text
                write_ini(self.ini_path, apply_values(out, changes, preset_keys), stamp)
                # Re-read the replaced file, including edits from other tools.
                text, stamp = read_snapshot(self.ini_path)
                disk = parse_values(text, preset_keys)
        except (OSError, ValueError) as exc:
            # Keep the edit and try again: a value the user changed has to reach
            # the file, and a silent failure would leave it only on screen.
            self.retries += 1
            if self.retries <= self.MAX_RETRIES:
                self.status.configure(text=f"Could not save: {exc}. Retrying.")
                self._schedule(self.WRITE_DELAY_MS * 10)
            else:
                self.status.configure(
                    text=f"Could not save: {exc}. Edits are kept; change a value to retry.")
            return False
        self.pending.clear()
        self.deletes.clear()
        self.retries = 0
        self.stamp = stamp
        self._sync_values(disk)
        if changes or removals:
            self.writes += 1
            self.last_write = time.strftime("%H:%M:%S")
            parts = []
            if changes:
                parts.append("%d saved" % len(changes))
            if removals:
                parts.append("%d removed" % len(removals))
            self.status.configure(text=", ".join(parts) + " at " + self.last_write)
        return True

    def _poll(self):
        try:
            stamp = file_stamp(os.stat(self.ini_path))
        except OSError:
            stamp = None
        preset_stamp = None
        if self._is_body():
            try:
                preset_stamp = file_stamp(self.base_path.stat())
            except OSError:
                pass
        if self.pending and self._job is None:
            self._schedule()  # Retry a failed save against the latest file.
        elif stamp != self.stamp or (self._is_body() and preset_stamp != self.preset_stamp):
            self.reload()
        self.root.after(self.POLL_MS, self._poll)

    def reset_knob(self, key):
        """Restore the selected body’s saved value or its shared-preset inheritance."""
        knob = KNOBS_BY_KEY[key]
        if not self._is_body():
            row = self.rows.get(key)
            value = self._default_value(knob)
            if row:
                row.set_value(value)
            self.commit(key, value)
            return
        self._restore_body_keys((key,))

    def _restore_body_keys(self, keys):
        if self.body_defaults is None:
            self.reload()
            if self.body_defaults is None:
                return
        for key in keys:
            if key in self.body_defaults:
                raw = self.body_defaults[key]
                self.deletes.discard(key)
                self.pending[key] = raw
            else:
                self.pending.pop(key, None)
                self.deletes.add(key)
        self._schedule()
        self.status.configure(text="Restoring the saved body preset")

    def _reset_all(self):
        if self._is_body():
            self._restore_body_keys(KNOBS_BY_KEY)
            return
        for knob in KNOBS:
            row = self.rows.get(knob.key)
            value = self._default_value(knob)
            if row:
                row.set_value(value)
            self.commit(knob.key, value)

    def close(self):
        focused = self.root.focus_get()
        for row in self.rows.values():
            if row.entry == focused:
                row._from_entry()
                break
        if self._flush():
            self.root.destroy()


