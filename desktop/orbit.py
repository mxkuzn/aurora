"""Aurora Orbit • controls are loaded only on demand."""

import os, sys, json, time, subprocess as sp, calendar, datetime, re, shutil, fcntl, math
from pathlib import Path as P

os.umask(0o077)
h = P.home()
b = h / ".local/share/aurora-local"
sys.path.insert(0, str(b))
import manage as m
from catalog import themes, catalog

n = m.current()
d = b / n
bg, panel, accent, alt, third, warn, text, dim, line, hover, ink = json.loads(
    (d / "colors.json").read_text()
)
symbol = catalog[n][2]
rad = catalog[n][1]
s = h / ".local/state/aurora-local/orbit"
s.mkdir(exist_ok=True, parents=True)
rt = P(os.environ["XDG_RUNTIME_DIR"]) / (
    "aurora-orbit-" + P(os.getenv("NIRI_SOCKET", "preview")).stem
)
rt.mkdir(exist_ok=True, mode=0o700)
bin = h / ".local/bin"
orb = str(bin / "aurora-orbit")
app = str(bin / "aurora")
preview = os.environ.get("AURORA_PREVIEW")


def read(f, default=""):
    try:
        return P(f).read_text().strip()
    except OSError:
        return default


def obj(f, default=None):
    try:
        return json.loads(read(f))
    except ValueError:
        return default


def save(f, v):
    m.put(f, json.dumps(v, ensure_ascii=False))


def get(*cmd, timeout=2):
    try:
        return sp.check_output(
            cmd, text=True, stderr=sp.DEVNULL, timeout=timeout
        ).strip()
    except (OSError, sp.SubprocessError):
        return ""


def call(*cmd):
    return sp.run(cmd, check=True, timeout=8)


def spawn(*cmd):
    sp.Popen(
        cmd,
        start_new_session=True,
        stdin=sp.DEVNULL,
        stdout=sp.DEVNULL,
        stderr=sp.DEVNULL,
    )


def note(t):
    spawn("notify-send", "-a", "Aurora", "Aurora Orbit", t)


def nc(*cmd):
    return get("noctalia", "msg", *cmd)


def niri(what):
    return json.loads(get("niri", "msg", "-j", what))


def locked():
    return json.loads(nc("status"))["locked"]


def phase():
    hr = time.localtime().tm_hour
    return (
        "dawn"
        if 6 <= hr < 9
        else "day"
        if 9 <= hr < 18
        else "dusk"
        if 18 <= hr < 22
        else "night"
    )


def light():
    with (b / "lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        if locked():
            return
        name = m.current()
        if name not in themes:
            return
        old = m.read(m.nc)
        t = re.sub(
            "(/" + name + '/orbit-)(day|dawn|dusk|night|off)([.]svg")',
            lambda x: x[1] + phase() + x[3],
            old,
        )
        if t != old:
            m.validate({m.nc: t})
            if old == m.read(m.nc) and not locked():
                try:
                    m.put(m.nc, t)
                    m.refresh()
                except Exception:
                    m.put(m.nc, old)
                    m.refresh()
                    raise


def reconnect(arg):
    import studio

    if locked():
        return
    ws = {str(w["id"]): w for w in niri("workspaces")}
    outputs = niri("outputs")
    # Move a surviving nonempty workspace as one unit, never move a window by title.
    for key, out in json.loads(arg).items():
        w = ws.get(key)
        if (
            w
            and w["active_window_id"]
            and w["output"] != out
            and out in outputs
            and outputs[out]["logical"]
        ):
            studio.action(
                "MoveWorkspaceToMonitor", reference={"Id": w["id"]}, output=out
            )


def project():
    candidate = read(s / "project")
    if candidate and P(candidate).is_dir():
        return P(candidate)
    return None


def git(folder, *args):
    return get(
        "git",
        "--no-optional-locks",
        "-c",
        "core.fsmonitor=false",
        "-C",
        str(folder),
        *args,
    )


def projectset(path):
    p = P(path).expanduser().resolve()
    root = git(p, "rev-parse", "--show-toplevel")
    if not root:
        return False
    m.put(s / "project", root)
    return True


def pct(path):
    u = shutil.disk_usage(path)
    return f"{u.free / (1 << 30):.1f} GiB free of {u.total / (1 << 30):.0f} GiB"


def temps():
    v = {}
    for hw in P("/sys/class/hwmon").glob("hwmon*"):
        name = read(hw / "name")
        if name not in ("coretemp", "nvme"):
            continue
        t = read(hw / "temp1_input")
        if t.isdigit():
            v.setdefault(name, []).append(int(t) // 1000)
    return v


def icon_folder(path, kind):
    p = P(path)
    if not p.is_dir():
        raise ValueError("Choose a folder")
    if kind not in ("code", "art", "archive", "clear"):
        raise ValueError("Category")
    uri = (b / "active" / ("dir-" + kind + ".svg")).as_uri()
    if kind == "clear":
        call("gio", "set", "-d", str(p), "metadata::custom-icon")
    else:
        call("gio", "set", str(p), "metadata::custom-icon", uri)


def main(op="center", arg="", kind=""):
    if op == "reconnect":
        return reconnect(arg)
    if op == "light":
        return light()
    if op == "category":
        return icon_folder(arg, kind)
    if not preview and locked():
        return
    ui(op, arg)


def ui(op, arg):
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import Gtk as G, Gdk, GLib, GtkLayerShell as L, GdkPixbuf

    os.environ["GTK_THEME"] = "Adwaita:dark"
    wheel = op == "wheel"
    win = G.OffscreenWindow() if preview else G.Window()
    win.set_name("orbit")
    win.set_title("Aurora · Orbit")
    win.set_decorated(False)
    if not preview:
        L.init_for_window(win)
        L.set_namespace(win, "aurora-orbit")
        L.set_layer(win, L.Layer.OVERLAY)
        L.set_keyboard_mode(win, L.KeyboardMode.ON_DEMAND)
        L.set_exclusive_zone(win, -1)
        if wheel:
            outs = niri("outputs")
            out = outs.get(arg, {}).get("logical")
            if out:
                display = Gdk.Display.get_default()
                mon = display.get_monitor_at_point(out["x"] + 1, out["y"] + 1)
                if mon:
                    L.set_monitor(win, mon)
            for e, x in [(L.Edge.LEFT, 55), (L.Edge.TOP, 105)]:
                L.set_anchor(win, e, True)
                L.set_margin(win, e, x)
        else:
            for e, x in [(L.Edge.RIGHT, 18), (L.Edge.TOP, 49)]:
                L.set_anchor(win, e, True)
                L.set_margin(win, e, x)
    css = G.CssProvider()
    css.load_from_data(
        f"""
 #orbit, #orbit * {{color:{text};font:14px "Inter";box-shadow:none;text-shadow:none;}}
 #orbit {{background:alpha({bg},0.96);border:1px solid {line};border-radius:{rad + 5}px;}}
 #orbit button,#orbit entry {{background:alpha({panel},.96);border:1px solid {line};border-radius:{rad}px;padding:10px 12px;}}
 #orbit button:hover,#orbit button:focus {{background:{hover};border-color:{accent};}}
 #orbit .lit {{color:{accent};font-weight:bold;}}
 #orbit .head {{font: bold 23px "Inter";letter-spacing:-.4px;}}
 #orbit .badge {{font:bold 12px "Inter";color:{accent};letter-spacing:1.6px;}}
 #orbit .dim {{color:{dim};font-size:13px;}}
 #orbit .detail {{font:bold 15px "Inter";color:{alt};}}
 #orbit .mark {{color:{accent};font: bold 30px "Inter";}}
 #orbit button.selected {{background:{hover};border-color:{accent};}}
 #orbit button.day {{padding:5px 8px;min-width:32px;}}
 #orbit button.node {{padding:2px 3px;border-radius:{rad * 2 + 3}px;}}
 #orbit .node label {{font: bold 13px "Inter";}}
 #orbit .node image {{color:{accent};}}
 #orbit .pill {{background:{panel};border:1px solid {line};border-radius:{rad}px;padding:12px;}}
 #orbit .close {{padding:4px 10px;}}
 #orbit separator {{background:{line};min-height:1px;}}
 """.encode()
    )
    G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 950)

    def add(p, x, fill=False):
        p.pack_start(x, fill, fill, 0)
        return x

    def box(row=False, gap=9):
        return G.Box(
            orientation=G.Orientation.HORIZONTAL if row else G.Orientation.VERTICAL,
            spacing=gap,
        )

    def cls(w, c):
        w.get_style_context().add_class(c)
        return w

    def label(v, cl="normal", center=False):
        l = cls(G.Label(label=str(v)), cl)
        l.set_xalign(0.5 if center else 0)
        return l

    def button(title, fn, cl=""):
        x = G.Button()
        if isinstance(title, str):
            x.set_label(title)
        else:
            x.add(title)
        if cl:
            cls(x, cl)

        def clicked(*a):
            try:
                fn()
            except Exception as e:
                note(str(e)[:135])

        x.connect("clicked", clicked)
        return x

    def close(*a):
        win.destroy()

    def run(*cmd):
        close()
        spawn(*map(str, cmd))

    def go(page):
        run(orb, page)

    def action(name):
        run(app, name)

    def panel_open(tab):
        run("noctalia", "msg", "panel-toggle", "control-center", tab)

    def row(*items):
        r = add(root, box(True))
        r.set_homogeneous(True)
        for title, fn in items:
            add(r, button(title, fn), True)
        return r

    def cap(t):
        add(root, label(t, "badge"))

    def mark(sz):
        return G.Image.new_from_pixbuf(
            GdkPixbuf.Pixbuf.new_from_file_at_scale(str(d / "mark.svg"), sz, sz, True)
        )

    def pill(a, v):
        c = cls(box(gap=5), "pill")
        add(c, label(a, "dim"))
        add(c, label(v, "head"))
        return c

    def pair(*cells):
        r = add(root, box(True))
        r.set_homogeneous(True)
        for c in cells:
            add(r, c, True)

    def back():
        go("center")

    if wheel:
        area = G.Fixed()
        area.set_size_request(498, 498)
        win.add(area)
        # Static, theme-coloured dial. Nothing runs once the short fade ends.
        ring = rt / (n + "-wheel.svg")
        artwork = f'<svg xmlns="http://www.w3.org/2000/svg" width="498" height="498" viewBox="0 0 498 498"><defs><radialGradient id="core"><stop stop-color="{hover}" stop-opacity=".64"/><stop offset="1" stop-color="{panel}" stop-opacity="0"/></radialGradient></defs><circle cx="249" cy="249" r="240" fill="url(#core)"/><g fill="none" stroke="{accent}" stroke-opacity=".4"><circle cx="249" cy="249" r="179"/><circle cx="249" cy="249" r="118"/><circle cx="249" cy="249" r="111" stroke-dasharray="2 7"/></g>'
        for i in range(8):
            artwork += f'<g transform="rotate({i * 45 + 22.5},249,249)" stroke="{alt}" fill="{panel}"><path d="M249 57l5 13-5 13-5-13Z"/><path opacity=".6" d="M249 86v38M244 114l5 10 5-10"/></g>'
        m.put(ring, artwork + "</svg>")
        area.put(G.Image.new_from_file(str(ring)), 0, 0)
        area.put(mark(88), 205, 176)
        c = label(n.upper(), "badge", True)
        c.set_size_request(176, 24)
        area.put(c, 161, 274)
        items = [
            ("Controls", "preferences-system", back),
            ("Calendar", "x-office-calendar", lambda: go("calendar")),
            ("Project", "folder-remote", lambda: go("project")),
            ("Files", "folder", lambda: run(bin / "aurora-thunar", h)),
            (
                "Terminal",
                "utilities-terminal",
                lambda: run(bin / "aurora-tools", "drop"),
            ),
            ("Notes", "document-edit", lambda: action("memo")),
            ("Themes", "applications-graphics", lambda: action("themes")),
            ("Studio", "preferences-desktop", lambda: action("studio")),
        ]
        for j, (title, ic, fn) in enumerate(items):
            theta = math.pi * j / 4
            content = box(gap=5)
            ic = (
                ic + "-symbolic"
                if G.IconTheme.get_default().has_icon(ic + "-symbolic")
                else ic
            )
            icon = G.Image.new_from_icon_name(ic, G.IconSize.LARGE_TOOLBAR)
            add(content, icon, True)
            add(content, label(title, "normal", True))
            x = button(content, fn, "node")
            x.set_size_request(110, 73)
            area.put(
                x,
                round(194 + 179 * math.sin(theta)),
                round(212 - 179 * math.cos(theta)),
            )
        x = button("Close", close, "close")
        x.set_size_request(98, 29)
        area.put(x, 200, 308)
    else:
        root = box(gap=12)
        root.set_border_width(21)
        root.set_size_request(500, -1)
        win.add(root)
        r = add(root, box(True, 12))
        add(r, mark(50))
        title = {
            "center": "Orbit",
            "calendar": "Calendar",
            "project": "Project",
            "system": "System",
        }.get(op, "Aurora")
        col = add(r, box(gap=3), True)
        add(col, label(n.upper() + "    /    AURORA", "badge"))
        add(col, label(title, "head"))
        if op != "center":
            add(r, button("Back", back, "close"))
        add(r, button("×", close, "close"))
        add(root, G.Separator())
    if op == "center":
        row(
            ("Themes", lambda: action("gallery")),
            ("Studio", lambda: action("studio")),
            ("System", lambda: go("system")),
        )
        row(
            ("Calendar", lambda: go("calendar")),
            ("Project", lambda: go("project")),
            ("Notes", lambda: action("memo")),
        )
        row(
            ("Noctalia controls", lambda: panel_open("system")),
            ("Tools", lambda: action("menu")),
        )
    elif op == "system":
        cap("TEMPERATURES & USAGE")
        t = temps()
        pair(
            pill("CPU", str(t.get("coretemp", ["—"])[0]) + " °C"),
            pill("SSD", " / ".join(map(str, t.get("nvme", []))) + " °C"),
        )
        g = get(
            "nvidia-smi",
            "--query-gpu=temperature.gpu,utilization.gpu,power.draw",
            "--format=csv,noheader",
        )
        parts = g.split(", ")
        if len(parts) == 3:
            g = "   ·   ".join(
                [parts[0] + " °C", parts[1], parts[2].replace(" W", " W")]
            )
        add(root, label("GPU    " + (g or "Unavailable"), "lit"))
        row(
            ("Processes", lambda: run("foot", "btop")),
            ("Details", lambda: run(bin / "aurora-tools", "info")),
        )
        cap("STORAGE")
        add(root, label("System   ·   " + pct("/")))
        row(("Drives", lambda: action("disks")), ("Refresh", lambda: go(op)))
    elif op == "project":
        cap("LOCAL REPOSITORY")
        path = project()

        def choose():
            win.hide()
            folder = get(
                "zenity",
                "--file-selection",
                "--directory",
                "--title=Select a project folder",
                timeout=300,
            )
            if folder:
                if not projectset(folder):
                    note("Not a Git repository")
            go("project")

        if path:
            branch = git(path, "branch", "--show-current") or git(
                path, "rev-parse", "--short", "HEAD"
            )
            count = len(
                git(
                    path, "status", "--porcelain", "--untracked-files=normal"
                ).splitlines()
            )
            add(root, label(path.name[:35], "head"))
            add(
                root,
                label("⑂   " + branch[:32] + "    ·    Changes  " + str(count), "lit"),
            )
            for l in git(path, "log", "-3", "--format=%h  %s").splitlines()[:3]:
                add(root, label(l[:47], "dim"))
            row(
                (
                    "LazyGit",
                    lambda: run("foot", "--working-directory", path, "lazygit"),
                ),
                ("VS Code", lambda: run("code", path)),
                ("Files", lambda: run(bin / "aurora-thunar", path)),
            )
        else:
            add(root, label("Select a project to see its current branch,", "dim"))
            add(root, label("changes and the last three commits.", "dim"))
        row(("Select project", choose), ("Refresh", lambda: go("project")))
    elif op == "calendar":
        day = datetime.date.fromisoformat(arg) if arg else datetime.date.today()
        events = s / "days.json"
        days = obj(events, {})
        key = day.isoformat()
        mon = "January February March April May June July August September October November December".split()

        def goto(date):
            run(orb, "calendar", date.isoformat())

        first = day.replace(day=1)
        r = add(root, box(True))
        add(
            r,
            button(
                "‹",
                lambda: goto((first - datetime.timedelta(1)).replace(day=1)),
                "close",
            ),
        )
        add(r, label(mon[day.month - 1] + " " + str(day.year), "lit", True), True)
        add(
            r,
            button(
                "›",
                lambda: goto((first + datetime.timedelta(32)).replace(day=1)),
                "close",
            ),
        )
        r = add(root, box(True, 4))
        r.set_homogeneous(True)
        for wd in "Mo Tu We Th Fr Sa Su".split():
            add(r, label(wd, "dim", True), True)
        for week in calendar.monthcalendar(day.year, day.month):
            r = add(root, box(True, 4))
            r.set_homogeneous(True)
            for number in week:
                if not number:
                    add(r, label(" "), True)
                    continue
                date = day.replace(day=number)
                x = button(
                    str(number) + (" •" if days.get(date.isoformat()) else ""),
                    lambda t=date: goto(t),
                    "day",
                )
                if number == day.day:
                    cls(x, "selected")
                add(r, x, True)
        cap("EVENTS    /    " + day.strftime("%d.%m"))

        def update(idx=None, remove=False):
            with (s / "days.lock").open("a") as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                if obj(events, {}) != days:
                    note("The list changed. Reopen this date")
                    return
                rows = days.setdefault(key, [])
                if idx is None:
                    if not entry.get_text().strip():
                        return
                    rows.append([entry.get_text().strip()[:150], False])
                elif remove:
                    rows.pop(idx)
                else:
                    rows[idx][1] = not rows[idx][1]
                if not rows:
                    days.pop(key)
                save(events, days)
            goto(day)

        tasks = box(gap=5)
        for idx, (v, done) in enumerate(days.get(key, [])):
            t = add(tasks, box(True))
            x = button(
                ("✓   " if done else "○   ") + v[:37], lambda j=idx: update(j), "close"
            )
            x.set_tooltip_text(v)
            add(t, x, True)
            add(t, button("×", lambda j=idx: update(j, True), "close"))
        if days.get(key):
            scroll = G.ScrolledWindow()
            scroll.set_policy(G.PolicyType.NEVER, G.PolicyType.AUTOMATIC)
            scroll.set_size_request(442, min(110, len(days[key]) * 39))
            scroll.add(tasks)
            add(root, scroll)
        r = add(root, box(True))
        entry = add(r, G.Entry(), True)
        entry.set_placeholder_text("Event or task")
        entry.connect("activate", lambda x: update())
        add(r, button("+", update))
        row(
            ("Today", lambda: go("calendar")),
            ("Notepad", lambda: action("memo")),
            ("Month", lambda: panel_open("calendar")),
        )
    win.connect("destroy", lambda *_: G.main_quit())
    win.connect(
        "key-press-event", lambda w, e: close() if e.keyval == Gdk.KEY_Escape else False
    )
    win.show_all()
    if preview:

        def take():
            win.get_pixbuf().savev(preview, "png", [], [])
            close()
            return False

        GLib.timeout_add(260, take)
    else:
        if wheel:
            win.set_opacity(0.16)

            def fade():
                v = min(1.0, win.get_opacity() + 0.12)
                win.set_opacity(v)
                return v < 1.0

            GLib.timeout_add(21, fade)
        win.connect(
            "focus-out-event", lambda *_: close() if win.get_visible() else False
        )
    G.main()


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        if not preview:
            note("Action failed  ·  " + str(exc)[:96])
        raise
