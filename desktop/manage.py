from pathlib import Path as P
import os, sys, stat, json, tomllib, re, subprocess as sp, shutil, tempfile, fcntl, time

os.umask(0o077)
h = P.home()
b = h / ".local/share/aurora-local"
state = ".local/state/noctalia/settings.toml"
nc = ".config/noctalia/config.toml"
nk = ".config/niri/config.kdl"
ak = ".config/niri/aurora-local.kdl"
from catalog import themes


def palette(name):
    return "Amethyst" if name == "static" else name.title()


q = json.dumps


def run(*a, **kw):
    return sp.run(a, check=True, **kw)


def get(*a):
    return sp.check_output(a, text=True).strip()


def put(p, t):
    p = h / p
    if p.is_symlink():
        raise RuntimeError("symlink " + str(p))
    p.parent.mkdir(parents=True, exist_ok=True)
    data = t.encode() if isinstance(t, str) else t
    if p.exists() and p.read_bytes() == data:
        return
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        f.write(data)
        if p.exists():
            os.fchmod(f.fileno(), stat.S_IMODE(p.stat().st_mode))
    os.replace(f.name, p)


def read(p):
    return (h / p).read_text() if (h / p).exists() else ""


def old(p):
    if (h / p).is_symlink():
        raise RuntimeError(str(p))
    return (h / p).read_bytes() if (h / p).exists() else None


def revert(p, t):
    if t is None:
        (h / p).unlink(missing_ok=True)
    else:
        put(p, t)


def current():
    return read(b / "current").strip()


def select(name):
    tmp = b / ".next"
    tmp.unlink(missing_ok=True)
    tmp.symlink_to(name)
    os.replace(tmp, b / "active")
    put(b / "current", name + "\n")


prefs = b / "options.json"
history = h / ".local/state/aurora-local" / "editions.json"


def options():
    return json.loads(read(prefs) or "{}")


def wall_theme(name, cfg):
    w = cfg.get("wall")
    return w if w in themes else name


def wallpaper(name):
    return read(b / wall_theme(name, options()) / "wall")


def wall_mode(cfg):
    return "span" if cfg.get("span") else ("pair" if cfg.get("pair", True) else "same")


def display_walls(name, wall, cfg):
    second = b / wall_theme(name, cfg) / "companion.png"
    pair = wall_mode(cfg) == "pair" and second.is_file()
    screens = json.loads(read(b / "outputs.json"))
    if len(screens) == 1:
        return {screens[0]: wall}
    if cfg.get("swap", False):
        screens = screens[::-1]
    return {screens[0]: wall, screens[1]: str(second) if pair else wall}


def edition():
    return dict(theme=current(), options=options(), minimal=(b / "minimal").is_file())


def remember(entry):
    if entry["theme"] not in themes:
        return
    rows = json.loads(read(history) or "[]")
    if not rows or rows[0][1] != entry:
        put(history, q([[time.strftime("%d.%m %H:%M"), entry]] + rows[:19]))


def settings(text, name, pal, wall):
    cfg = options()
    screens = display_walls(name, wall, cfg)
    seen = set()
    parts = re.split(r"(?m)(?=^[ \t]*\[)", text)
    out = ""
    for p in parts:
        sec = p.strip().split("\n")[0].strip("[]")
        if sec.split(".")[0] in ("bar", "desktop_widgets", "lockscreen_widgets"):
            continue
        if sec == "theme":
            p = re.sub("(?m)^[ \t]*(custom_palette|source|mode) *=.*\n", "", p)
            p = (
                p.rstrip()
                + '\nsource = "custom"\nmode = "dark"\ncustom_palette = '
                + q(pal)
                + "\n\n"
            )
        if sec == "wallpaper":
            p = re.sub(
                "(?m)^[ \t]*(transition_duration|transition|fill_mode) *=.*\n", "", p
            )
            fill = "span" if cfg.get("span") else "crop"
            duration = [
                850,
                435,
                880,
                690,
                738,
                480,
                920,
                650,
                725,
                460,
                585,
                545,
                810,
                620,
            ][themes.index(name)]
            p = (
                p.rstrip()
                + '\nfill_mode = "'
                + fill
                + '"\ntransition = ["'
                + "disc"
                + '"]\ntransition_duration = '
                + str(duration)
                + ".0\n\n"
            )
        monitor = (
            sec.removeprefix("wallpaper.monitors.").strip('"')
            if sec.startswith("wallpaper.monitors.")
            else ""
        )
        if sec in ("wallpaper.default", "wallpaper.last") or monitor in screens:
            if monitor:
                seen.add(monitor)
            path = screens.get(monitor, wall)
            p, count = re.subn(
                r"(?m)^([ \t]*)path\s*=.*", lambda m: m[1] + "path = " + q(path), p
            )
            if not count:
                p = p.rstrip() + "\n    path = " + q(path) + "\n\n"
        out += p
    for monitor, path in screens.items():
        if monitor not in seen:
            out += "\n[wallpaper.monitors." + monitor + "]\npath = " + q(path) + "\n"
    a, z = map(tomllib.loads, (text, out))
    assert a.get("idle") == z.get("idle") and a.get("shell") == z.get("shell")
    assert all(z["wallpaper"]["monitors"][k]["path"] == v for k, v in screens.items())
    assert (
        z["theme"]["custom_palette"] == pal
        and z["wallpaper"]["default"]["path"] == wall
    )
    return out


def appearance(name):
    text = read(b / name / "aurora.kdl")
    cfg = options()
    mode = cfg.get("mode")
    if mode in ("game", "focus"):
        head, body = text.split("window-rule {", 1)
        text = "layout {\n    gaps 4\n    focus-ring { off; }\n    border { off; }\n    shadow { off; }\n}\n"
        if mode == "game":
            text += "animations { off; }\n"
        text += "window-rule {" + body
        if mode == "game":
            text = re.sub(r"(?m)^    opacity .+$", "    opacity 1.0", text).replace(
                "blur true", "blur false"
            )
            text += "\nwindow-rule { opacity 1.0; }\n"
    elif cfg.get("gaps") and cfg.get("single"):
        text = text.replace("layout {", "layout {\n    gaps 6", 1)
    return text


def minimal(text):
    text = text.replace("auto_hide = false", "auto_hide = true")
    text = re.sub(
        r'(?m)^end = \["cpu".*',
        'end = ["network", "volume", "battery", "notifications", "orbit"]',
        text,
    )
    widgets = tomllib.loads(text)["desktop_widgets"]["widget_order"]
    keep = [i for i in widgets if i.startswith(("clock-", "actions-"))]
    text = text.replace(q(widgets), q(keep))
    text = re.sub(
        r'(?ms)^\[desktop_widgets\.widget\."(?:aura-|date-).*?(?=^\[|\Z)', "", text
    )
    text = text.replace("aurora/shortcuts:actions", "aurora/shortcuts:minimal").replace(
        "aurora/shortcuts:side", "aurora/shortcuts:quietside"
    )

    def move(m):
        return re.sub(r"(?m)^cy = .*", "cy = 578.0", m[0]).replace(
            "box_width = 362.0", "box_width = 156.0"
        )

    return re.sub(
        r'(?ms)^\[desktop_widgets\.widget\."actions-.*?(?=^\[|\Z)', move, text
    )


initial = """config_version = 20
[dock]
enabled = false
[theme]
[theme.templates]
enable_builtin_templates = false
enable_community_templates = false
[wallpaper]
[wallpaper.default]
"""


def render(name, first=False):
    import orbit_hooks

    if name not in themes:
        raise ValueError(name)
    text = orbit_hooks.shade(read(b / name / "noctalia.toml"))
    if (b / "minimal").is_file():
        text = minimal(text)
    mode = options().get("mode")
    if mode in ("game", "focus"):
        text = text.replace(
            "[desktop_widgets]\nenabled = true", "[desktop_widgets]\nenabled = false"
        )
    if mode == "game":
        text = re.sub(
            r"(?m)^background_opacity = .+$", "background_opacity = 1.0", text
        ).replace("auto_hide = false", "auto_hide = true")
    return {
        nc: text,
        state: settings(read(state) or initial, name, palette(name), wallpaper(name)),
        ak: appearance(name),
    }


def validate(changes):
    with tempfile.TemporaryDirectory() as t:
        root = P(t)
        for f in [nc, state, ak]:
            data = changes.get(f, read(f))
            if f != ak:
                tomllib.loads(data)
            put(root / f, data)
        shutil.copytree(
            h / ".config/noctalia/palettes", root / ".config/noctalia/palettes"
        )
        env = dict(
            os.environ,
            HOME=t,
            XDG_CONFIG_HOME=t + "/.config",
            XDG_STATE_HOME=t + "/.local/state",
            XDG_CACHE_HOME=t + "/.cache",
            XDG_DATA_HOME=t + "/.local/share",
        )
        for cmd in [
            ["niri", "validate", "-c", root / ak],
            ["noctalia", "config", "validate"],
        ]:
            check = sp.run(cmd, env=env, capture_output=True, text=True)
            if check.returncode:
                raise ValueError(check.stdout + check.stderr)


def refresh():
    if not os.getenv("NIRI_SOCKET"):
        return
    sp.run(["noctalia", "msg", "config-reload"])
    if (b / "aurora-edge").exists():
        unit = ["systemctl", "--user"]
        if (
            sp.run(unit + ["is-enabled", "--quiet", "aurora-crest.service"]).returncode
            == 0
        ):
            quiet = (b / "minimal").exists() or options().get("mode") in (
                "focus",
                "game",
            )
            sp.run(
                unit
                + ["--no-block", "stop" if quiet else "restart", "aurora-crest.service"]
            )


def adjust(delta=None, back=None, target=None, compact=None, first=False):
    with (b / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        prior = edition()
        cfg = prior["options"].copy()
        if not first and read(ak) != appearance(prior["theme"]):
            raise RuntimeError(
                "The generated Niri file was edited. Back up your changes before switching."
            )
        if back is not None:
            saved = json.loads(read(history))[back][1]
            target, compact = saved["theme"], saved["minimal"]
            cfg = saved["options"].copy()
            cfg.update(mode="normal", single=False)
        cfg.update(delta or {})
        name = target or prior["theme"]
        if name not in themes:
            raise ValueError(name)
        flag = b / "minimal"
        files = [prefs, flag, nc, state, ak, b / "current", history]
        original = {p: old(p) for p in files}
        try:
            put(prefs, q(cfg))
            if compact is True:
                put(flag, "on")
            elif compact is False:
                flag.unlink(missing_ok=True)
            changes = render(name, first)
            validate(changes)
            if old(state) != original[state] or old(nc) != original[nc]:
                raise RuntimeError("Noctalia changed during validation. Try again.")
            for path, data in changes.items():
                put(path, data)
            select(name)
            if prior != edition():
                remember(prior)
        except BaseException:
            for p, data in original.items():
                if p in (state, nc, ak) and (
                    "changes" not in locals() or read(p) != changes[p]
                ):
                    continue
                revert(p, data)
            if prior["theme"] in themes:
                select(prior["theme"])
            raise
        if not first:
            refresh()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "status"
    if arg == "status":
        print(q(edition(), indent=2))
    elif arg == "check":
        for n in themes:
            validate(render(n))
            print(n, "OK")
    elif arg == "minimal":
        adjust(compact=not (b / "minimal").exists())
    elif arg in ("compact", "full"):
        adjust(compact=arg == "compact")
    elif arg in ("focus", "game", "normal"):
        adjust({"mode": arg})
    elif arg == "toggle":
        adjust(target=themes[(themes.index(current()) + 1) % len(themes)])
    elif arg in themes:
        adjust(target=arg)
    else:
        raise SystemExit(
            "Choose status, check, compact, full, toggle, normal, focus, game or a theme name."
        )
