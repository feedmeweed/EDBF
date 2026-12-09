#!/usr/bin/env python3
"""EDBF live settings for the disc, flare and ship lighting.

Usage:
    python3 ed_knob_tuner.py
"""

import os
from pathlib import Path
import re
import sys

import tkinter as tk

# The tuner is importable: tests and docs reach for these names here, while the
# parts themselves live in knobs.py, ini_io.py, widgets.py and app.py.
from knobs import (KNOBS, KNOBS_BY_KEY, ENV_KNOBS, LIVE, RELAUNCH, ENVONLY,
                   STEPS, pos_of, value_of)
from ini_io import (resolve_ini, resolve_settings, read_ini, parse_values, apply_values,
                    remove_keys, write_ini, fmt_value, read_snapshot,
                    file_stamp, parse_number, INI_KEY_LIMIT)
from widgets import (BG, FIELD, BORDER, INK, MUTED, ACCENT, SHIFT_MASK,
                     CTRL_MASK, ALT_MASK, Tooltip, Slider, Row)
from app import Tuner


# --- self-test ---

def self_test(path):
    import difflib
    import shutil
    import tempfile

    src = read_ini(path)
    disk = parse_values(src)
    print("ini        :", path)
    print("keys parsed:", len(disk))

    known_present = [k for k in KNOBS_BY_KEY if k in disk]
    known_absent = [k for k in KNOBS_BY_KEY if k not in disk]
    print("known in file : %d" % len(known_present))
    print("known missing : %s" % (", ".join(known_absent) or "none"))

    unknown = [k for k in disk if k not in KNOBS_BY_KEY]
    print("unknown keys  : %s" % (", ".join(unknown) or "none"))

    tmpdir = tempfile.mkdtemp(prefix="edknob-")
    try:
        scratch = os.path.join(tmpdir, "edbf_disc.ini")
        shutil.copyfile(path, scratch)

        tilt = KNOBS_BY_KEY["EDPROBE_DISC_TILT"]
        payload = {}
        for key in known_absent:
            knob = KNOBS_BY_KEY[key]
            payload[key] = fmt_value(knob.kind, knob.default)
        payload[tilt.key] = fmt_value(tilt.kind, 123.0)

        out = apply_values(src, payload)
        write_ini(scratch, out)
        back = read_ini(scratch)
        reparsed = parse_values(back)

        fails = []

        def check(name, cond):
            print(("  PASS  " if cond else "  FAIL  ") + name)
            if not cond:
                fails.append(name)

        check("TILT rewritten to 123", reparsed.get(tilt.key) == "123")
        check("no other value changed",
              all(reparsed.get(k) == v for k, v in disk.items()
                  if k != tilt.key and k not in known_absent))
        check("unknown keys still present",
              all(k in reparsed for k in unknown))
        check("every missing known key appended",
              all(k in reparsed for k in known_absent) or not known_absent)

        comment_before = [l for l in src.splitlines() if l.lstrip().startswith("#")]
        comment_after = [l for l in back.splitlines() if l.lstrip().startswith("#")]
        check("all %d comment lines survive" % len(comment_before),
              comment_before == comment_after[:len(comment_before)])

        check("no line lost", len(back.splitlines()) >= len(src.splitlines()))

        # idempotent: a second identical write must not append anything again
        out2 = apply_values(back, payload)
        check("second write is a no-op on already-correct keys",
              out2 == back)

        # A body overlay accepts its last valid assignment.
        doubled = ("# body: twice\n"
                   "EDPROBE_DISC_SPIN_RATE=60\n"
                   "EDPROBE_DISC_TPEAK=60000\n"
                   "# body: twice\n"
                   "EDPROBE_DISC_SPIN_RATE=1\n"
                   "EDPROBE_DISC_TPEAK=190000\n")
        check("duplicate key: the last assignment is the value shown",
              parse_values(doubled, preset_keys=()) == {"EDPROBE_DISC_SPIN_RATE": "1",
                                        "EDPROBE_DISC_TPEAK": "190000"})
        once = apply_values(doubled, {"EDPROBE_DISC_SPIN_RATE": "7"}, preset_keys=())
        check("duplicate key: an edit reaches every copy",
              once.count("EDPROBE_DISC_SPIN_RATE=7") == 2
              and "EDPROBE_DISC_SPIN_RATE=60" not in once)
        check("duplicate key: rewriting is idempotent",
              apply_values(once, {"EDPROBE_DISC_SPIN_RATE": "7"}, preset_keys=()) == once)
        check("duplicate key: untouched keys keep both copies",
              once.count("EDPROBE_DISC_TPEAK=60000") == 1
              and once.count("EDPROBE_DISC_TPEAK=190000") == 1)

        print()
        changed = [l for l in difflib.unified_diff(
            src.splitlines(), back.splitlines(), "before", "after", n=0,
            lineterm="") if l[:1] in "+-" and not l[:3] in ("+++", "---")]
        print("changed lines (%d):" % len(changed))
        for line in changed:
            print("   ", line)

        print()
        print("SELF-TEST:", "PASS" if not fails else "FAIL " + ", ".join(fails))
        return 0 if not fails else 1
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# --- main ---

def _profile_label(path):
    """Name for a body file: its '# body: ...' header, else the file stem."""
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for index, line in enumerate(handle):
                if index > 8:
                    break
                text = line.strip()
                if text.startswith("#") and "body:" in text:
                    name = text.split("body:", 1)[1].strip()
                    if name:
                        # A long comment can't widen the dropdown.
                        return name if len(name) <= 40 else name[:39].rstrip() + "\u2026"
    except OSError:
        pass
    return path.stem


def main(argv):
    ini = None
    profiles_dir = None
    base = None
    test_requested = False
    args = list(argv[1:])
    while args:
        a = args.pop(0)
        if a in ("-h", "--help"):
            print(__doc__)
            return 0
        if a == "--ini":
            if not args:
                print("--ini needs a path", file=sys.stderr)
                return 2
            ini = args.pop(0)
        elif a == "--profiles":
            if not args:
                print("--profiles needs a directory", file=sys.stderr)
                return 2
            profiles_dir = args.pop(0)
        elif a == "--base":
            if not args:
                print("--base needs a path", file=sys.stderr)
                return 2
            base = args.pop(0)
        elif a == "--self-test":
            test_requested = True
        else:
            print("unknown argument: %s" % a, file=sys.stderr)
            return 2

    path, default_profiles = resolve_settings(ini or base)
    if base:
        base = Path(base).expanduser().absolute()
        default_profiles = base.parent / "real_bodies"
    for supplied in (path if ini else None, base):
        if supplied is not None and not supplied.is_file():
            print("no ini at %s" % supplied, file=sys.stderr)
            return 2
    # Whatever --ini pointed at stays the shared preset even when a body folder
    # takes over the editing list.
    preset = path if os.path.isfile(path) else None
    profiles = None
    asked_for_profiles = bool(profiles_dir)
    if not profiles_dir and not test_requested:
        profiles_dir = default_profiles if default_profiles.is_dir() else None
    if profiles_dir:
        directory = Path(profiles_dir).expanduser().absolute()
        files = sorted((p for p in directory.glob("*.ini") if p.is_file()),
                       key=lambda p: _profile_label(p).lower())
        if not files and asked_for_profiles:
            print("no .ini files in %s" % directory, file=sys.stderr)
            return 2
        profiles = [(_profile_label(p), p) for p in files]
        if files:
            print("using body files in %s" % directory, file=sys.stderr)
        if files and (asked_for_profiles or preset is None):
            if base is None and preset is None:
                base = path
            path = files[0]
    if base is None and preset and profiles:
        known = {Path(p).resolve() for _label, p in profiles}
        if Path(preset).resolve() not in known:
            base = preset
    if not os.path.isfile(path):
        print("no ini at %s" % path, file=sys.stderr)
        print("Keep the tuner folder beside edbf_disc.ini, or pass --ini PATH.", file=sys.stderr)
        return 2

    if test_requested:
        return self_test(path)
    root = tk.Tk()
    Tuner(root, path, profiles=profiles, base_path=base)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
