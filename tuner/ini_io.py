"""Reading, rewriting and formatting the INI the game and the DLL both read."""

import math
import os
from pathlib import Path, PureWindowsPath
import re

# CFG_MAX in src/edprobe.c. The base ini plus one body file share this budget.
INI_KEY_LIMIT = 128

def _mod_directory():
    here = Path(__file__).resolve().parent
    for folder in (here, here.parent):
        if (folder / "edbf_disc.ini").is_file() or (folder / "EliteDangerous64.exe").is_file():
            return folder
    if here.name == "tools" and here.parent.name == "EDBF":
        root = here.parent.parent
    else:
        for folder in (here, here.parent):
            if (folder / "real_bodies").is_dir():
                return folder
        root = here.parent if here.name == "tuner" else here
    products = root / "Products"
    odyssey = products / "elite-dangerous-odyssey-64"
    if odyssey.is_dir():
        return odyssey
    presets = sorted(products.glob("*/edbf_disc.ini"))
    return presets[0].parent if len(presets) == 1 else root


def _runtime_roots(mod):
    """Return the DLL's data, legacy and game search locations, plus its C drive."""
    if os.name == "nt":
        local = os.environ.get("LOCALAPPDATA")
        temp = os.environ.get("TEMP") or os.environ.get("TMP")
        bases = [Path(base) for base in (local, temp) if base]
        drive = Path("C:/")
    else:
        compat = os.environ.get("STEAM_COMPAT_DATA_PATH")
        steamapps = next((p for p in mod.parents if p.name == "steamapps"), None)
        if compat:
            prefix = Path(compat) / "pfx"
        elif os.environ.get("WINEPREFIX"):
            prefix = Path(os.environ["WINEPREFIX"])
        elif steamapps:
            prefix = steamapps / "compatdata" / "359320" / "pfx"
        else:
            return [mod], None
        drive = prefix / "drive_c"
        user_dir = drive / "users" / "steamuser"
        if not user_dir.is_dir() and os.environ.get("USER"):
            user_dir = drive / "users" / os.environ["USER"]
        local = user_dir / "AppData" / "Local"
        bases = [local, local / "Temp"]
    data = mod
    for base in bases:
        directory = base / "EDBF"
        probe = directory if directory.exists() else base
        if probe.is_dir() and os.access(probe, os.W_OK):
            data = directory
            break
    return [data, drive, mod], drive


def _body_override(value, mod, drive):
    if os.name != "nt":
        win = PureWindowsPath(value)
        if win.drive and win.is_absolute() and drive is not None:
            letter = win.drive.lower()
            if win.drive.startswith("\\\\"):
                return drive.parent / "dosdevices" / "unc" / win.drive.lstrip("\\").replace("\\", "/") / Path(*win.parts[1:])
            root = drive if letter == "c:" else drive.parent / "dosdevices" / letter
            return root.joinpath(*win.parts[1:])
        value = value.replace("\\", "/")
    return mod / value


def resolve_settings(explicit=None):
    """Locate the shared preset and body directory independently of the process cwd."""
    if explicit:
        ini = Path(explicit).expanduser().absolute()
        return ini, ini.parent / "real_bodies"
    mod = _mod_directory()
    ini = mod / "edbf_disc.ini"
    bodies = mod / "real_bodies"
    if not (mod / "EliteDangerous64.exe").is_file():
        # An unpacked mod is its own editable copy, even on a machine running Elite.
        return ini, bodies
    roots, drive = _runtime_roots(mod)
    ini = next((root / ini.name for root in roots if (root / ini.name).is_file()), ini)
    override = os.environ.get("EDPROBE_DISC_BODY_DIR")
    if override:
        bodies = _body_override(override, mod, drive)
    else:
        bodies = next((root / bodies.name for root in roots if (root / bodies.name).is_dir()), bodies)
    return ini, bodies


def resolve_ini(explicit=None):
    return str(resolve_settings(explicit)[0])


def read_snapshot(path):
    # A replaced file may have the same timestamp as its predecessor.
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as f:
        text = f.read()
        return text, file_stamp(os.fstat(f.fileno()))


def file_stamp(stat):
    return stat.st_mtime_ns, stat.st_size, stat.st_ino


def read_ini(path):
    return read_snapshot(path)[0]


def body_defaults_path(path):
    path = Path(path)
    return path.parent / ".defaults" / path.name


def remember_body_defaults(path, text):
    """Store the original body overlay once, including which keys it inherits."""
    import tempfile
    dest = body_defaults_path(path)
    if not dest.exists():
        dest.parent.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
            tmp.write(text.encode("utf-8", "surrogateescape"))
        try:
            # Publish the entire snapshot only if another tuner hasn't already saved one.
            try:
                os.link(tmp.name, dest)
            except FileExistsError:
                pass
        finally:
            os.unlink(tmp.name)
    return read_ini(dest)


def parse_number(raw):
    """Read a finite C float from an entire token (cfg_float in edprobe.c)."""
    if "_" in raw or not raw.isascii():
        raise ValueError("invalid number")
    try:
        if raw.lower().lstrip("+-").startswith("0x"):
            value = float.fromhex(raw)
        else:
            value = float(raw)
    except OverflowError as exc:
        raise ValueError("number out of range") from exc
    if not math.isfinite(value) or abs(value) > float.fromhex("0x1.fffffep127"):
        raise ValueError("number out of range")
    return value


_SETTING = re.compile(r"[ \t]*([^#;=\s][^=]*?)[ \t]*=[ \t]*([^#;\s]+)[ \t]*(?:[#;].*)?")


def _settings(text, preset_keys=None):
    """Yield valid numeric assignments and their exact spans.

    A shared preset keeps its first valid assignment. A body overlay can replace
    any key admitted by the preset or an earlier body line, even at the key limit.
    """
    seen = set(preset_keys or ())
    offset = 0
    for line in text.splitlines(keepends=True):
        start = offset
        offset += len(line)
        line = line.rstrip("\r\n")
        if len(line.encode("utf-8", "surrogateescape")) > 510:
            continue
        match = _SETTING.fullmatch(line)
        if not match:
            continue
        key, raw = match.groups()
        if len(key.encode("utf-8", "surrogateescape")) >= 40:
            continue
        if key in seen and preset_keys is None:
            continue
        try:
            parse_number(raw)
        except ValueError:
            continue
        if key not in seen:
            if len(seen) == INI_KEY_LIMIT:
                continue
            seen.add(key)
        yield key, raw, start + match.start(2), start + match.end(2)


def parse_values(text, preset_keys=None):
    return {key: raw for key, raw, _, _ in _settings(text, preset_keys)}


def apply_values(text, values, preset_keys=None):
    """Replace only requested numeric tokens. Append missing keys in INI order.

    Preserve shadowed lines in the shared preset. Keep duplicate body overrides
    synchronized as the tuner does when editing layered profiles.
    """
    replacements = []
    seen = set()
    for key, _, start, end in _settings(text, preset_keys):
        seen.add(key)
        if key in values:
            replacements.append((start, end, values[key]))
    missing = {key: raw for key, raw in values.items() if key not in seen}
    if len(seen.union(preset_keys or (), missing)) > INI_KEY_LIMIT:
        raise ValueError("the game reads at most %d distinct INI keys" % INI_KEY_LIMIT)
    for start, end, raw in reversed(replacements):
        text = text[:start] + raw + text[end:]
    if missing:
        newline = "\r\n" if "\r\n" in text else "\n"
        if text and not text.endswith("\n"):
            text += newline
        text += "".join(key + "=" + raw + newline for key, raw in missing.items())
    return text


def remove_keys(text, keys):
    """Drop the lines that set these keys. Comments, other keys and order survive."""
    kept = []
    for line in text.splitlines(True):
        body = line.lstrip(" \t")
        if not body.startswith(("#", ";")):
            head = body.split("=", 1)
            if len(head) == 2 and head[0].strip() in keys:
                continue
        kept.append(line)
    return "".join(kept)


def write_ini(path, text, expected_stamp=None):
    """Replace atomically, retaining file permissions and a newer editor's changes."""
    import tempfile

    path = Path(path).resolve()
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", errors="surrogateescape",
                                         newline="", dir=path.parent, delete=False) as f:
            tmp = f.name
            f.write(text)
        try:
            stat = path.stat()
        except FileNotFoundError:
            stat = None
        if expected_stamp is not None and (stat is None or file_stamp(stat) != expected_stamp):
            raise OSError("the INI changed during the save")
        if stat is not None:
            os.chmod(tmp, stat.st_mode & 0o777)
        os.replace(tmp, path)
        tmp = None
    finally:
        if tmp is not None:
            os.unlink(tmp)


def fmt_value(kind, value):
    if kind in ("i", "bool"):
        return str(int(round(value)))
    return "%.6g" % value
