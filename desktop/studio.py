"""Aurora desktop tools. All user interfaces and probes run on demand."""

import math
import os, sys, time, json, re, fcntl, socket, subprocess as sp, shutil, random, traceback
from pathlib import Path as P
import manage as m
from catalog import themes, catalog

os.umask(0o077)
h = P.home()
b = P(__file__).resolve().parent
state = h / ".local/state/aurora-local"
run = P(os.environ["XDG_RUNTIME_DIR"])
store = run / ("aurora-" + P(os.environ["NIRI_SOCKET"]).stem)
store.mkdir(exist_ok=True, mode=0o700)
shots = h / "Pictures/Screenshots"
runtime = P("/usr")
renv = dict(os.environ)
cur = (b / "current").read_text().strip()
bg, card, a, gold, c, red, fg, sub, line, hi, inv = json.loads(
    (b / cur / "colors.json").read_text()
)
get = m.get


def start(*args, **kw):
    return sp.Popen(args, start_new_session=True, **kw)


def tool(*args):
    return start("/usr/bin/python", b / "studio.py", *map(str, args))


def load(f, d=None):
    return json.loads(f.read_text()) if f.is_file() else d


def save(f, v):
    m.put(f, json.dumps(v, ensure_ascii=False))


def note(text, alert=False):
    sp.run(
        [
            "notify-send",
            "-i",
            b / cur / "mark.svg",
            "-u",
            "critical" if alert else "normal",
            "-a",
            "Aurora",
            "Aurora",
            str(text),
        ]
    )


def ipc(request):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(4)
        s.connect(os.environ["NIRI_SOCKET"])
        s.sendall(json.dumps(request).encode() + b"\n")
        s.shutdown(socket.SHUT_WR)
        r = json.loads(s.makefile().readline())
        if "Ok" not in r:
            raise ValueError(r)
        return r["Ok"]


def action(what, **kw):
    return ipc({"Action": {what: kw}})


def act(*a):
    return get("niri", "msg", "action", *map(str, a))


def niri(what):
    return json.loads(get("niri", "msg", "-j", what))


def active():
    return next(w for w in niri("workspaces") if w["is_focused"])


def videos():
    return [
        w
        for w in niri("windows")
        if re.fullmatch("picture[- ]in[- ]picture", w["title"] or "", re.I)
    ]


def defaults(**params):
    with open(b / "lock", "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        save(m.prefs, m.options() | params)


def move(wid, ws):
    action("MoveWindowToWorkspace", window_id=wid, reference={"Id": ws}, focus=False)


def pip(op, arg=""):
    f = state / "pip-size.json"
    if op == "pin":
        defaults(pin=arg)
    if op == "restore":
        time.sleep(0.24)
    wins = videos()
    if op == "restore":
        wins = [w for w in wins if w["id"] == int(arg)]
    if not wins:
        return
    w = wins[0]
    wid = w["id"]
    lay = w["layout"]
    if op == "save":
        pos = lay["tile_pos_in_workspace_view"]
        if w["is_floating"] and pos:
            size = lay["window_size"]
            if min(size) > 50:
                save(f, [*map(round, pos), *size])
        return
    pin = m.options().get("pin")
    if op == "pin" and not pin:
        move(wid, active()["id"])
    if pin and op in ["restore", "pin"]:
        target = next(
            (x for x in niri("workspaces") if x["is_active"] and x["output"] == pin),
            None,
        )
        if target and target["id"] != w["workspace_id"]:
            move(wid, target["id"])
            time.sleep(0.12)
            w = next(x for x in videos() if x["id"] == wid)
    out = next(x["output"] for x in niri("workspaces") if x["id"] == w["workspace_id"])
    r = niri("outputs")[out]["logical"]
    width, height = lay["window_size"]
    if op == "restore" and f.exists():
        x, y, width, height = load(f)
        width = min(width, r["width"] - 30)
        height = min(height, r["height"] - 65)
        for dim, value in [("width", width), ("height", height)]:
            act("set-window-" + dim, "--id", wid, value)
        y = max(0, y - (0 if m.options().get("mode") in ("game", "focus") else 30))
    elif op == "corner":
        x = 14 if "l" in arg else r["width"] - width - 14
        y = 14 if "t" in arg else r["height"] - height - 48
    else:
        return
    act(
        "move-floating-window",
        "--id",
        wid,
        "-x",
        max(0, min(x, r["width"] - width)),
        "-y",
        max(0, min(y, r["height"] - height)),
    )


def game_state():
    cfg = m.options()
    playing = cfg.get("steam") and any(
        re.fullmatch(r"steam_app_\d+", w["app_id"] or "") for w in niri("windows")
    )
    if playing and cfg.get("mode", "normal") == "normal":
        m.adjust({"mode": "game", "steam_active": True, "single": False})
    elif not playing and cfg.get("steam_active") and cfg.get("mode") == "game":
        m.adjust({"mode": "normal", "steam_active": False, "single": False})


def steam_toggle():
    defaults(steam=not m.options().get("steam"))
    game_state()


def spacing():
    cfg = m.options()
    if not cfg.get("gaps") or cfg.get("mode", "normal") != "normal":
        return
    ws = active()["id"]
    single = (
        sum(w["workspace_id"] == ws and not w["is_floating"] for w in niri("windows"))
        == 1
    )
    if single != cfg.get("single"):
        m.adjust({"single": single})


def scratch(w):
    f = store / "scratch"
    data = load(f, {})
    current = active()
    wid = str(w["id"])
    if wid in data:
        move(w["id"], current["id"])
        data.pop(wid)
        act("focus-window", "--id", wid)
    else:
        spaces = [
            x
            for x in niri("workspaces")
            if x["output"] == current["output"] and x["id"] != current["id"]
        ]
        scratch = next((x for x in spaces if x["id"] in data.values()), None)
        if scratch is None:
            scratch = next(
                (
                    x
                    for x in reversed(sorted(spaces, key=lambda x: x["idx"]))
                    if not x["active_window_id"]
                ),
                None,
            )
        if not scratch:
            return note("No empty workspace. Switch workspaces and try again.")
        move(w["id"], scratch["id"])
        data[wid] = scratch["id"]
    save(f, data)


def scene(n):
    groups = {
        "Code": [("code",), ("foot",), ("firefox", "--new-window", "about:blank")],
        "Play": [("steam",), ("firefox", "--new-window", "about:blank")],
        "Writing": [("nautilus", str(h / "Documents")), ("obsidian",), ("mousepad",)],
    }
    for args in groups[n]:
        if shutil.which(args[0]):
            start(*args)
            time.sleep(0.4)


def check(auto=False):
    versions = [get("niri", "--version"), get("noctalia", "--version")]
    f = state / "versions.json"
    if auto and versions == load(f):
        return
    for n in themes:
        m.validate(m.render(n, False))
    save(f, versions)
    note("All 14 themes passed validation  ·  " + "  /  ".join(versions))


def monitor_set(settings):
    def change(name, *a):
        res = get("niri", "msg", "output", name, *map(str, a))
        if "not found" in res.lower():
            raise ValueError(res)

    on = [n for n, s in settings.items() if s]
    if not on:
        raise ValueError("At least one display must stay on")
    for name in on:
        v = settings[name]
        change(name, "on")
        change(name, "mode", v[0])
        change(name, "scale", v[1])
        change(name, "position", "set", *v[2:])
    if not any(d["logical"] for k, d in niri("outputs").items() if k in on):
        raise ValueError("Display did not turn on")
    for name, v in settings.items():
        if not v:
            change(name, "off")


def modefmt(md):
    return f"{md['width']}x{md['height']}@{md['refresh_rate'] / 1000:.3f}"


def monitor_get(outputs):
    return {
        n: (
            [
                modefmt(o["modes"][o["current_mode"]]),
                o["logical"]["scale"],
                o["logical"]["x"],
                o["logical"]["y"],
            ]
            if o["logical"]
            else None
        )
        for n, o in outputs.items()
    }


def watchdog(path):
    token = P(path)
    time.sleep(20)
    if token.exists():
        monitor_set(load(token))
        token.unlink(missing_ok=True)


def cache():
    # Only disposable preview caches. Never follow symlinks or touch open app profiles.
    for d in (h / ".cache/aurora-local/previews",):
        if d.is_dir() and d.resolve() == d:
            for f in d.rglob("*"):
                try:
                    if (
                        f.is_file()
                        and not f.is_symlink()
                        and f.suffix.lower() in (".png", ".jpg", ".webp", ".jpeg")
                        and time.time() - f.stat().st_mtime > 30 * 86400
                    ):
                        yield f, f.stat()
                except OSError:
                    pass


def clean(files):
    total = 0
    for f, st in files:
        try:
            if f.resolve() == f and f.stat() == st:
                f.unlink()
                total += st.st_size
        except OSError:
            pass
    note("Old thumbnails removed  ·  %.1f MiB" % (total / 2**20))


def read(p, d=""):
    try:
        return p.read_text().strip()
    except OSError:
        return d


def battery():
    bat = P("/sys/class/power_supply/BAT0")

    def val(key):
        return int(read(bat / key, "0")) / 1e6

    en, full, design, pwr = [
        val(k) for k in ("energy_now", "energy_full", "energy_full_design", "power_now")
    ]
    status = read(bat / "status")
    if not pwr:
        pwr = val("current_now") * val("voltage_now")
    left = (en if status == "Discharging" else full - en) / pwr if pwr else None
    return [
        f"{read(bat / 'capacity', '—')} %   ·   "
        + {
            "Discharging": "Discharging",
            "Charging": "Charging",
            "Full": "Full",
            "Not charging": "Plugged in",
        }.get(status, status),
        "Battery power     " + ("%.2f W" % pwr if pwr else "unavailable"),
        ("Time left    %d h %02d min" % (left, int(left * 60) % 60))
        if left
        else "Estimate available while discharging",
        f"Current charge    {en:.1f} Wh     /     Full capacity    {full:.1f} Wh",
        ("Battery health    %.1f %%" % (100 * full / design))
        if design
        else "Battery health unavailable",
    ]


def disks():
    return json.loads(
        get(
            "lsblk",
            "-Jbo",
            "NAME,TYPE,MODEL,SIZE,TRAN,LABEL,MOUNTPOINT,FSTYPE,FSAVAIL,FSUSE%",
        )
    )["blockdevices"]


def eject(d):
    now = next(x for x in disks() if x["name"] == d["name"])
    if now["tran"] != "usb" or now["model"] != d["model"] or now["size"] != d["size"]:
        raise ValueError("Drive changed")
    for part in now.get("children", [now]):
        if part.get("mountpoint"):
            if not part["mountpoint"].startswith(("/run/media/", "/media/")):
                raise ValueError("System mount")
            get("udisksctl", "unmount", "-b", "/dev/" + part["name"])
    get("udisksctl", "power-off", "-b", "/dev/" + now["name"])
    note("Drive disconnected")


recunit = "aurora-screen.service"


def recording():
    return (
        sp.run(["systemctl", "--user", "is-active", "--quiet", recunit]).returncode == 0
    )


def record(output, audio):
    if recording():
        return
    dest = h / "Videos" / "Aurora"
    dest.mkdir(parents=True, exist_ok=True)
    f = dest / time.strftime("Screen-%Y%m%d-%H%M%S.mkv")
    if shutil.disk_usage(dest).free < 512 * 2**20:
        raise ValueError("Not enough free space to record")
    cmd = [
        "wf-recorder",
        "-c",
        "libx264",
        "-p",
        "preset=ultrafast",
        "-p",
        "crf=24",
        "-f",
        str(f),
    ]
    if output == "region":
        sel = sp.run(
            [runtime / "bin/slurp", "-c", a], env=renv, text=True, capture_output=True
        )
        if sel.returncode:
            return
        geom = sel.stdout.strip()
        x, y, w, ht = map(
            int, re.fullmatch(r"(-?\d+),(-?\d+) (\d+)x(\d+)", geom).groups()
        )
        output = next(
            (
                name
                for name, o in niri("outputs").items()
                if (r := o["logical"])
                and r["x"] <= x
                and r["y"] <= y
                and x + w <= r["x"] + r["width"]
                and y + ht <= r["y"] + r["height"]
            ),
            None,
        )
        if not output:
            return note("Select an area within a single display")
        cmd += ["-g", geom]
    cmd += ["-o", output]
    if audio:
        cmd += ["--audio=" + audio]
    get(
        "systemd-run",
        "--user",
        "--collect",
        "--property=PartOf=graphical-session.target",
        "--unit=" + recunit,
        "--property=KillSignal=SIGINT",
        "--property=TimeoutStopSec=15",
        *cmd,
    )
    time.sleep(0.8)
    if not recording():
        raise RuntimeError("Could not start recording")
    note("Recording  ·  Aurora → Studio → Stop")
    try:
        while recording():
            time.sleep(2)
            if shutil.disk_usage(dest).free < 400 * 2**20:
                break
            if json.loads(get("noctalia", "msg", "status"))["locked"]:
                break
    finally:
        if recording():
            get("systemctl", "--user", "stop", recunit)
    note("Recording saved  ·  " + str(f))


def edit(file, tool):
    start(
        runtime / "bin/satty",
        "--filename",
        file,
        "--initial-tool",
        tool,
        "--output-filename",
        shots / "Edit-%Y%m%d-%H%M%S.png",
        "--copy-command",
        "wl-copy",
        env=renv,
    )


def recognize(f):
    import desk

    t = desk.recognize("ocr", f.read_bytes())
    if t:
        desk.clip(t)
    note("Text copied" if t else "No text found")


def shot_file(name):
    f = shots / name
    if not (
        f.parent == shots
        and f.suffix.lower() == ".png"
        and f.is_file()
        and f.resolve() == f
    ):
        raise ValueError("Screenshot unavailable")
    return f


def ui(page, arg=""):
    import panels as ui_style
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import Gtk as G, Gdk, GLib, GdkPixbuf, GtkLayerShell as L

    preview = os.getenv("AURORA_PREVIEW")
    os.environ["GTK_THEME"] = "Adwaita:dark"
    shot = page == "shot"
    memo = page == "memo"
    win = G.OffscreenWindow() if preview else G.Window()
    win.set_name("studio")
    win.set_title("Aurora · Notepad" if memo else "Aurora · Studio")
    if not preview and not memo:
        win.set_decorated(False)
        L.init_for_window(win)
        L.set_namespace(win, "aurora-studio")
        L.set_layer(win, L.Layer.TOP if shot else L.Layer.OVERLAY)
        L.set_keyboard_mode(
            win, L.KeyboardMode.NONE if shot else L.KeyboardMode.ON_DEMAND
        )
        if shot:
            for e in [L.Edge.RIGHT, L.Edge.BOTTOM]:
                L.set_anchor(win, e, True)
                L.set_margin(win, e, 23)
    ui_style.mount(win, cur)

    def add(parent, w, expand=False):
        parent.pack_start(w, expand, expand, 0)
        return w

    def box(row=False, gap=10):
        return G.Box(
            orientation=G.Orientation.HORIZONTAL if row else G.Orientation.VERTICAL,
            spacing=gap,
        )

    def cls(w, s):
        w.get_style_context().add_class(s)
        return w

    def label(s, style="normal", limit=0):
        w = cls(G.Label(label=s, xalign=0), style)
        if limit:
            w.set_max_width_chars(limit)
            w.set_ellipsize(3)
        return w

    def image(path, w, ht):
        return G.Image.new_from_pixbuf(
            GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), w, ht, True)
        )

    def close(*_):
        win.destroy()

    def btn(s, fn=None, selected=False, exit=True):
        w = G.Button()
        w.add(ui_style.label(s, "buttontext", center=True) if isinstance(s, str) else s)
        if selected:
            cls(w, "focus")

        def clicked(*_):
            try:
                if exit:
                    close()
                if isinstance(fn, str):
                    tool(fn)
                elif fn:
                    fn()
            except Exception as e:
                traceback.print_exc()
                note(str(e)[:140], True)

        w.connect("clicked", clicked)
        return w

    def row(parent=None):
        r = add(parent or root, box(True, 9))
        return r

    def grid(parent, items, count):
        g = G.Grid(column_homogeneous=True, row_spacing=9, column_spacing=9)
        for i, t in enumerate(items):
            name, hint, fn, *s = t
            glyph = {
                "Check all 14 themes": "checks",
                "History": "history",
                "Cleanup": "trash",
                "Code": "code",
                "Play": "device-gamepad-2",
                "Writing": "writing-sign",
            }.get(name)
            z = (
                ui_style.tile(glyph, name, hint)
                if glyph
                else ui_style.label(name, "buttontext", center=True)
            )
            g.attach(btn(z, fn, *s), i % count, i // count, 1, 1)
        add(parent, g)

    def scroller(parent, w, ht):
        z = G.ScrolledWindow()
        z.set_policy(G.PolicyType.NEVER, G.PolicyType.AUTOMATIC)
        z.set_size_request(w, ht)
        v = box()
        z.add(v)
        add(parent, z, True)
        return v

    def combo(parent, pairs, idx=0):
        w = G.ComboBoxText()
        for k, v in pairs:
            w.append(str(k), str(v))
        if pairs:
            w.set_active(idx)
        add(parent, w, True)
        return w

    def confirm(button, fn):
        def click(*_):
            if button.get_label() == "Confirm":
                close()
                try:
                    fn()
                except Exception as e:
                    note(str(e)[:150], True)
            else:
                button.set_label("Confirm")

        button.connect("clicked", click)

    cfg = m.options()
    mode = cfg.get("mode", "normal")
    root = box(False, 16 if page == "studio" else 12)
    root.set_border_width(15 if shot else 23)
    win.add(root)
    titles = dict(
        sticky="Note",
        studio="Studio",
        windows="Windows & Workspaces",
        gallery="Theme Settings",
        display="Displays",
        record="Screen Recording",
        shot="Screenshot",
        memo="Notepad",
        system="System",
        history="Theme History",
        disks="Storage",
        battery="Battery",
        clean="Cleanup",
        pip="Picture in Picture",
        keep="Keep changes?",
        scenes="Scenes",
        scratch="Hidden Windows",
    )

    def navigate(act):
        close()
        start(h / ".local/bin/aurora", act)

    def parent_page():
        close()
        tool("studio")

    links = []
    if page == "studio":
        links = [
            ("planet", "Orbit", lambda: navigate("orbit")),
            ("layout-grid", "Tools", lambda: navigate("menu")),
        ]
    elif page not in ("shot", "memo", "keep"):
        links = [("arrow-left", "Studio", parent_page)]
    ui_style.header(root, titles[page], links, close)
    if page == "studio":
        root.set_size_request(654, -1)
        r = cls(row(), "rail")
        r.set_homogeneous(True)
        r.set_spacing(3)
        for key, text, ic in [
            ("normal", "Normal", "device-desktop"),
            ("focus", "Focus", "focus"),
            ("game", "Game", "device-gamepad-2"),
        ]:
            choice = add(
                r,
                btn(
                    ui_style.pill(ic, text),
                    lambda k=key: m.adjust(
                        {"mode": k, "single": False, "steam_active": False}
                    ),
                    mode == key,
                ),
                True,
            )
            choice.set_tooltip_text(
                {
                    "normal": "Show desktop widgets",
                    "focus": "Hide desktop widgets and reduce gaps",
                    "game": "Hide widgets, animations and transparency",
                }[key]
            )
        rec = recording()
        sections = [
            (
                "DESKTOP",
                [
                    (
                        "Theme & layout",
                        "Wallpaper, colors and favorites",
                        "palette",
                        "gallery",
                    ),
                    (
                        "Displays",
                        "Profiles, refresh rate and scale",
                        "devices",
                        "display",
                    ),
                    (
                        "Windows & workspaces",
                        "Gaps and workspace names",
                        "layout-dashboard",
                        "windows",
                    ),
                    (
                        "Picture in picture",
                        "Screen and placement",
                        "picture-in-picture",
                        "pip",
                    ),
                    ("Hidden windows", "Hide or restore windows", "eye-off", "scratch"),
                    ("Scenes", "Code, play or write", "stack-2", "scenes"),
                ],
            ),
            (
                "TOOLS & SYSTEM",
                [
                    ("Notepad", "Markdown and tasks", "notes", "memo"),
                    (
                        "Stop recording" if rec else "Screen recording",
                        "Video and audio sources",
                        "video",
                        stop if rec else "record",
                    ),
                    ("Screenshots", "Open the latest capture", "screenshot", latest),
                    ("Storage", "Drives and temperatures", "database", "disks"),
                    ("Battery", "Power and time remaining", "battery-3", "battery"),
                    ("System", "Checks and maintenance", "settings", "system"),
                ],
            ),
        ]
        ui_style.groups(root, sections, btn)
    elif page == "gallery":
        n = arg if arg in themes else cur
        fav = cfg.get("favorites", [])
        duo = (b / n / "companion.png").is_file()
        if duo:
            pictures = [
                (P(m.read(b / n / "wall")), "Original"),
                (b / n / "companion.png", "Companion"),
            ]
            if cfg.get("swap"):
                pictures.reverse()
            r = row()
            for (path, kind), display in zip(pictures, ("Primary", "Secondary")):
                column = add(r, box(False, 6), True)
                add(column, ui_style.photo(path, 412, 232))
                add(column, label(display + "    /    " + kind, "muted"))
        else:
            add(root, ui_style.photo(b / n / "wallpaper.png", 780, 440))
        r = row()
        r.set_homogeneous(True)
        r.set_spacing(4)
        for i, t in enumerate(themes):
            tag = image(b / t / "mark.svg", 25, 25)
            if t in fav:
                wrap = box(True, 1)
                add(wrap, tag)
                add(wrap, label("★", "accent"))
                tag = wrap
            tag.set_halign(G.Align.CENTER)
            choice = cls(
                add(r, btn(tag, lambda t=t: tool("gallery", t), n == t), True), "index"
            )
            choice.set_tooltip_text(t.title() + "  ·  " + catalog[t][0])
        r = row()
        for title, idx in [("‹", -1), ("›", 1)]:
            add(
                r,
                btn(
                    title,
                    lambda i=idx: tool("gallery", themes[(themes.index(n) + i) % 14]),
                ),
            )
        add(r, label(n.title() + "   ·   " + catalog[n][0], "accent"), True)

        def favorite():
            defaults(favorites=[i for i in fav if i != n] if n in fav else fav + [n])
            tool("gallery", n)

        add(r, btn("★  Favorited" if n in fav else "☆  Favorite", favorite))
        if fav:
            add(
                r,
                btn(
                    "Random ★",
                    lambda: get(
                        h / ".local/bin/aurora-theme",
                        random.choice([i for i in fav if i != cur] or fav),
                    ),
                ),
            )
        r = row()
        add(
            r,
            btn(ui_style.pill("checks", "Full theme"), lambda: apply_theme(n), True),
            True,
        )
        add(r, btn("Wallpaper only", lambda: m.adjust({"wall": n})), True)
        add(r, btn("Colors only", lambda: apply_theme(n, True)), True)
        r = row()
        wall_layout = m.wall_mode(cfg)

        def layout_mode(key):
            m.adjust({"span": key == "span", "pair": key == "pair"})
            tool("gallery", n)

        cls(r, "rail")
        r.set_spacing(3)
        for key, title in [("pair", "Paired"), ("same", "Same"), ("span", "Span")]:
            add(r, btn(title, lambda k=key: layout_mode(k), wall_layout == key), True)

        def flip():
            m.adjust({"swap": not cfg.get("swap", False), "span": False, "pair": True})
            tool("gallery", n)

        if duo:
            add(r, btn("Swap displays", flip), True)
        r = row()
        add(
            r,
            btn(
                ui_style.pill("layout-grid", "Gallery"),
                lambda: start(h / ".local/bin/aurora", "gallery"),
            ),
        )
        add(r, btn(ui_style.pill("history", "History"), "history"))
        add(
            r,
            label(
                "Wallpaper    "
                + (cfg.get("wall") or cur).title()
                + "     /     Palette    "
                + cur.title(),
                "muted",
            ),
            True,
        )
    elif page == "history":
        rows = load(m.history, [])
        add(
            root,
            label(
                "Restore theme, wallpaper and desktop mode. Shortcuts stay unchanged.",
                "muted",
            ),
        )
        v = scroller(root, 540, 315)
        for i, (date, x) in enumerate(rows):
            o = x["options"]
            s = f"{date}      {x['theme'].title()}    /    {(o.get('wall') or x['theme']).title()}"
            add(
                v,
                btn(
                    s
                    + (
                        "   ·   "
                        + {"pair": "Pair", "same": "Same", "span": "Span"}[
                            m.wall_mode(o)
                        ]
                    )
                    + ("   ·   Compact" if x.get("minimal") else ""),
                    lambda i=i: m.adjust(back=i),
                ),
            )
        if not rows:
            add(v, label("The last 20 changes will appear here."))
    elif page == "windows":
        ws = active()
        add(
            root,
            label("Workspace " + str(ws["idx"]) + "    /    " + ws["output"], "tag"),
        )
        r = row()
        e = add(r, G.Entry(), True)
        e.set_placeholder_text("Name or symbol")
        e.set_text(ws["name"] or "")
        add(
            r,
            btn(
                "Apply",
                lambda: (
                    act("set-workspace-name", e.get_text().strip())
                    if e.get_text().strip()
                    else act("unset-workspace-name")
                ),
            ),
        )
        r = row()
        for s in ["DEV", "WEB", "CHAT", "DOC", "✦", "◆", "◉", "△"]:
            add(r, btn(s, lambda s=s: act("set-workspace-name", s)), True)
        add(
            root,
            label(
                "Clear the name to restore the number. Named workspaces persist when empty.",
                "muted",
            ),
        )
        add(
            root,
            btn(
                "Smart gaps   ·   " + ("on" if cfg.get("gaps") else "off"),
                toggle_spacing,
                cfg.get("gaps"),
            ),
        )
        add(
            root,
            label(
                "One tiled window — 6 px, otherwise 16 px. Gaps apply to both displays.",
                "muted",
            ),
        )
    elif page == "pip":
        add(
            root,
            label("Size and position are saved when you move the window.", "muted"),
        )
        grid(
            root,
            [
                (s, "", lambda k=k: pip("corner", k))
                for k, s in [
                    ("tl", "↖   Top left"),
                    ("tr", "↗   Top right"),
                    ("bl", "↙   Bottom left"),
                    ("br", "↘   Bottom right"),
                ]
            ],
            2,
        )
        add(root, label("WORKSPACE SWITCHING", "tag"))
        r = cls(row(), "rail")
        r.set_homogeneous(True)
        for k in [""] + [k for k, v in niri("outputs").items() if v["logical"]]:
            add(
                r,
                btn(k or "Follow", lambda k=k: pip("pin", k), cfg.get("pin", "") == k),
                True,
            )
        if not videos():
            add(
                root,
                label(
                    "Open PiP to pick a corner. You can pin a display in advance.",
                    "muted",
                ),
            )
    elif page == "scratch":
        s = load(store / "scratch", {})
        v = scroller(root, 600, 390)
        wins = niri("windows")
        here = active()["id"]
        for w in sorted(wins, key=lambda x: str(x["id"]) not in s):
            hidden = str(w["id"]) in s
            if not hidden and w["workspace_id"] != here:
                continue
            r = box(True)
            add(r, label("Restore" if hidden else "Hide", "accent"))
            add(
                r,
                label((w["app_id"] or "") + "   " + (w["title"] or ""), limit=44),
                True,
            )
            add(v, btn(r, lambda w=w: scratch(w)))
        add(
            root, label("Windows move to an empty workspace and keep running.", "muted")
        )
    elif page == "scenes":
        grid(
            root,
            [
                (n, desc, lambda n=n: scene(n))
                for n, desc in [
                    ("Code", "VS Code, terminal, Firefox"),
                    ("Play", "Steam and Firefox"),
                    ("Writing", "Files, Obsidian, Mousepad"),
                ]
            ],
            1,
        )
        add(
            root,
            btn(
                "Auto mode for Steam   ·   " + ("on" if cfg.get("steam") else "off"),
                steam_toggle,
                cfg.get("steam"),
            ),
        )
        add(
            root,
            label("Automatically use Game mode while playing a Steam game.", "muted"),
        )
        add(
            root,
            label(
                "Launch on this workspace. Apps may reuse existing windows.", "muted"
            ),
        )
    elif page == "record":
        if recording():
            add(root, btn("Stop", stop))
        else:
            add(root, label("RECORDING AREA", "tag"))
            out = combo(
                root,
                [(k, k) for k, v in niri("outputs").items() if v["logical"]]
                + [("region", "Select area")],
            )
            add(root, label("AUDIO SOURCE", "tag"))
            sources = [("", "Muted")]
            try:
                audio_inputs = json.loads(get("pactl", "-f", "json", "list", "sources"))
            except (OSError, sp.SubprocessError, ValueError):
                audio_inputs = []
            for x in audio_inputs:
                sources.append((x["name"], x["description"][:63]))
            audio = combo(root, sources)
            add(
                root,
                btn(
                    "Start recording",
                    lambda: tool(
                        "start-record", out.get_active_id(), audio.get_active_id()
                    ),
                ),
            )
        add(
            root,
            label(
                "Videos → Aurora   ·   MKV   /   H.264   ·   Stop in Studio", "muted"
            ),
        )
    elif page == "shot":
        f = shot_file(arg)

        def copy():
            sp.run(["wl-copy", "--type", "image/png"], input=f.read_bytes(), check=True)

        add(root, image(f, 354, 174))
        grid(
            root,
            [
                ("Copy", "", copy),
                ("Arrow", "", lambda: edit(f, "arrow")),
                ("Hide", "", lambda: edit(f, "blackout")),
                ("Text", "", lambda: recognize(f)),
                ("Folder", "", lambda: start("nautilus", "--select", f)),
                ("Trash", "", lambda: get("gio", "trash", f)),
            ],
            3,
        )
        add(root, label("The editor saves a separate copy.", "muted"))
        if not preview:
            GLib.timeout_add_seconds(12, close)
    elif page == "memo":
        f = h / "Documents/Aurora-Notes.md"
        f.parent.mkdir(exist_ok=True)
        lock = open(store / "memo.lock", "a")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            w = next(
                (x for x in niri("windows") if x["title"] == "Aurora · Notepad"), None
            )
            if w:
                act("focus-window", "--id", w["id"])
            return
        orig = m.read(f)
        r = row()
        view = G.TextView()
        view.set_wrap_mode(G.WrapMode.WORD_CHAR)
        view.set_left_margin(10)
        view.set_top_margin(10)
        buf = view.get_buffer()
        buf.set_text(orig)
        sw = G.ScrolledWindow()
        sw.set_size_request(400, 224)
        sw.add(view)
        add(root, sw, True)
        status = add(root, label("Notes in Documents", "muted"))
        timer = [0]

        def flush(*_):
            nonlocal orig
            timer[0] = 0
            data = buf.get_text(*buf.get_bounds(), True)
            if data == orig or preview:
                return False
            if m.read(f) != orig:
                m.put(state / "Notes-conflict.md", data)
                status.set_text(
                    "File changed. Draft saved in ~/.local/state/aurora-local"
                )
            else:
                m.put(f, data)
                orig = data
                status.set_text("Saved   ·   " + time.strftime("%H:%M"))
            return False

        def changed(*_):
            if timer[0]:
                GLib.source_remove(timer[0])
            timer[0] = GLib.timeout_add(480, flush)

        def toggle(*_):
            it = buf.get_iter_at_mark(buf.get_insert())
            it.set_line_offset(0)
            end = it.copy()
            end.forward_chars(6)
            s = buf.get_text(it, end, True)
            if s in ("- [ ] ", "- [x] "):
                buf.delete(it, end)
            buf.insert(it, "- [ ] " if s != "- [ ] " else "- [x] ")

        buf.connect("changed", changed)
        win.connect("destroy", flush)
        add(r, btn("☐   Task", toggle, exit=False))

        def pin_note():
            text = buf.get_text(*buf.get_bounds(), True)
            flush()
            if not text.strip():
                return
            tool("sticky")

        add(r, btn("Pin on top", pin_note))
        view.grab_focus()
    elif page == "sticky":
        if not preview:
            L.set_keyboard_mode(win, L.KeyboardMode.NONE)
            for e in [L.Edge.RIGHT, L.Edge.TOP]:
                L.set_anchor(win, e, True)
                L.set_margin(win, e, 55)
        t = (
            m.read(h / "Documents/Aurora-Notes.md")[:1000]
            .replace("- [ ] ", "☐  ")
            .replace("- [x] ", "☑  ")
        )
        area = scroller(root, 344, 240)
        lbl = add(area, label(t))
        lbl.set_line_wrap(True)
        lbl.set_line_wrap_mode(2)
        lbl.set_max_width_chars(36)
        add(root, btn("Edit", "memo"))
    elif page == "system":
        grid(
            root,
            [
                ("Check all 14 themes", "Versions and config", "check"),
                ("History", "Restore appearance", "history"),
                ("Cleanup", "Preview caches", "clean"),
            ],
            2,
        )
        add(
            root,
            label(
                get("niri", "--version") + "    /    " + get("noctalia", "--version"),
                "tag",
            ),
        )
    elif page == "clean":
        files = list(cache())
        add(root, label("Thumbnails older than 30 days", "tag"))
        add(
            root,
            label(
                "%d files   /   %.2f MiB"
                % (len(files), sum(st.st_size for _, st in files) / 2**20),
                "head",
            ),
        )
        v = scroller(root, 540, 195)
        for f, st in files[:80]:
            add(v, label("~/" + str(f.relative_to(h)), "muted", 64))
        if len(files) > 80:
            add(v, label("Showing the first 80 files of " + str(len(files))))
        if files:
            confirm(
                add(root, G.Button(label="Delete all old thumbnails")),
                lambda: clean(files),
            )
        else:
            add(v, label("No matching files."))
    elif page == "battery":
        info = [
            add(root, label(s, "head" if i == 0 else "muted"))
            for i, s in enumerate(battery())
        ]

        def refresh():
            for l, s in zip(info, battery()):
                l.set_text(s)
            return True

        GLib.timeout_add_seconds(4, refresh)
    elif page == "disks":
        v = scroller(root, 565, 365)
        for disk in disks():
            if disk["type"] != "disk" or disk["name"].startswith("zram"):
                continue
            temps = list(
                P("/sys/block", disk["name"], "device").glob("hwmon*/temp1_input")
            )
            temp = read(temps[0]) if temps else ""
            add(
                v,
                label(
                    (disk["model"] or disk["name"])
                    + "   ·   %.1f GiB" % (disk["size"] / 2**30)
                    + (
                        "   /   %.0f °C" % (int(temp) / 1000)
                        if temp
                        else "   /   no sensor"
                    ),
                    "tag",
                ),
            )
            for part in disk.get("children", [disk]):
                if not part["mountpoint"]:
                    continue
                r = row(v)
                add(
                    r,
                    label(
                        (part["label"] or part["name"]) + "   " + part["mountpoint"],
                        limit=36,
                    ),
                    True,
                )
                if part["fsavail"] is not None:
                    add(r, label("%.1f GiB free" % (part["fsavail"] / 2**30), "muted"))
            if disk["tran"] == "usb":
                confirm(
                    add(v, G.Button(label="Eject " + disk["name"])),
                    lambda disk=disk: eject(disk),
                )
    elif page == "display":
        outs = niri("outputs")
        old = monitor_get(outs)
        draw = add(root, G.DrawingArea())
        draw.set_size_request(610, 142)

        def paint(w, cr):
            o = [(k, v["logical"]) for k, v in outs.items() if v["logical"]]
            x0 = min(v["x"] for _, v in o)
            y0 = min(v["y"] for _, v in o)
            factor = min(
                590 / max(v["x"] + v["width"] - x0 for _, v in o),
                130 / max(v["y"] + v["height"] - y0 for _, v in o),
            )
            left = (
                w.get_allocated_width()
                - max(v["x"] + v["width"] - x0 for _, v in o) * factor
            ) / 2
            for k, v in o:
                x = left + (v["x"] - x0) * factor + 3
                y = 6 + (v["y"] - y0) * factor
                width = v["width"] * factor - 6
                height = v["height"] * factor - 6
                rad = min(12, width / 3, height / 3)
                cr.new_sub_path()
                for i, (dx, dy) in enumerate(
                    [
                        (width - rad, rad),
                        (width - rad, height - rad),
                        (rad, height - rad),
                        (rad, rad),
                    ]
                ):
                    cr.arc(x + dx, y + dy, rad, (i - 1) * math.pi / 2, i * math.pi / 2)
                cr.close_path()
                cr.set_source_rgb(*[z / 255 for z in bytes.fromhex(card[1:])])
                cr.fill_preserve()
                cr.set_source_rgb(*[z / 255 for z in bytes.fromhex(a[1:])])
                cr.stroke()
                cr.move_to(x + 15, y + 31)
                cr.set_font_size(15)
                cr.show_text(k)

        draw.connect("draw", paint)
        fields = {}
        for k, o in outs.items():
            r = row()
            add(r, label(k, "tag"))
            modes = list(dict.fromkeys(modefmt(md) for md in o["modes"]))
            sel = combo(
                r,
                [("off", "Off.")]
                + [(s, s.replace("@", "  ·  ") + " Hz") for s in modes],
                modes.index(old[k][0]) + 1 if old[k] else 0,
            )
            scales = sorted(
                set([1, 1.25, 1.5, 1.75, 2] + ([old[k][1]] if old[k] else []))
            )
            zoom = combo(
                r,
                [(s, str(round(s * 100)) + "%") for s in scales],
                scales.index(old[k][1]) if old[k] else 0,
            )
            fields[k] = sel, zoom

        def change(profile):
            new = {}
            x = 0
            for k in sorted(outs, key=lambda n: n.startswith("eDP")):
                sel, zoom = fields[k]
                mode = sel.get_active_id()
                sc = float(zoom.get_active_id())
                if (
                    profile == "Laptop"
                    and not k.startswith("eDP")
                    or profile == "External"
                    and k.startswith("eDP")
                    or profile == "Apply"
                    and mode == "off"
                ):
                    new[k] = None
                    continue
                if mode == "off":
                    mode = modefmt(outs[k]["modes"][0])
                new[k] = [mode, sc, x, 0]
                x += round(int(mode.split("x")[0]) / sc)
            if not any(new.values()):
                return note("Connect a display first")
            token = store / "display.json"
            if token.exists():
                return note("Confirm the previous settings first")
            save(token, old)
            tool("watchdog", token)
            monitor_set(new)
            time.sleep(0.65)
            tool("keep", token)

        r = row()
        for title in ["Laptop", "Both", "External", "Apply"]:
            add(r, btn(title, lambda t=title: change(t)), True)
        add(
            root,
            label(
                "Session only. Changes revert after 20 seconds unless confirmed.",
                "muted",
            ),
        )
    elif page == "keep":
        token = P(arg)
        add(root, label("Changes will revert unless confirmed."))
        add(root, btn("Keep", lambda: token.unlink(missing_ok=True)))
        GLib.timeout_add_seconds(19, close)
    win.connect("destroy", lambda *_: G.main_quit())
    win.connect(
        "key-press-event", lambda w, e: close() if e.keyval == Gdk.KEY_Escape else False
    )
    if preview:

        def take():
            win.get_pixbuf().savev(preview, "png", [], [])
            close()
            return False

        GLib.timeout_add(250, take)
    win.show_all()
    ui_style.ready()
    G.main()


def apply_theme(n, palette=False):
    wall = (m.options().get("wall") or cur) if palette else ""
    if m.options().get("wall", "") != wall:
        m.adjust({"wall": wall}, target=n)
    elif n != cur:
        get(h / ".local/bin/aurora-theme", n)


def latest():
    files = [f for f in shots.glob("*.png") if f.is_file() and not f.is_symlink()]
    if files:
        tool("shot", max(files, key=lambda x: x.stat().st_mtime).name)
    else:
        start("nautilus", shots)


def stop():
    get("systemctl", "--user", "stop", recunit)


def toggle_spacing():
    m.adjust({"gaps": not m.options().get("gaps"), "single": False})
    spacing()


def main(op="studio", *args):
    if op == "orbit-reconnect":
        import orbit

        orbit.main(op[6:], *args)
    elif op.startswith("pip-"):
        pip(op[4:], *args)
    elif op == "steam-state":
        game_state()
    elif op == "spacing":
        spacing()
    elif op == "watchdog":
        watchdog(*args)
    elif op == "start-record":
        record(*args)
    elif op in ["check", "check-update"]:
        check(op == "check-update")
    elif op == "shot":
        if (
            not args[0].startswith(".")
            and not json.loads(get("noctalia", "msg", "status"))["locked"]
        ):
            # One passive preview; a screenshot burst cannot start a stack of GTK panels.
            lock = open(store / "shot.lock", "a")
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return
            ui(op, *args)
    else:
        ui(op, *args)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except Exception as e:
        traceback.print_exc()
        if not os.getenv("AURORA_PREVIEW"):
            note("Aurora error  ·  " + str(e)[:135], True)
        sys.exit(1)
