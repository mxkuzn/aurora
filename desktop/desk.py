#!/usr/bin/python
import os, sys, subprocess as sp, json, re, time, io, fcntl, math
from pathlib import Path as P

os.umask(0o077)
h = P.home()
b = P(__file__).resolve().parent
from catalog import themes, catalog

cur = (b / "current").read_text().strip()
if cur not in themes:
    sys.exit(1)
d = b / cur
bin = h / ".local/bin"
store = h / ".local/state/aurora-local"
run = sp.run


def get(*args):
    return sp.check_output(args, text=True).strip()


def notify(text):
    run(["notify-send", "-a", "Aurora", "Aurora", text])


def start(*args):
    sp.Popen(
        args,
        start_new_session=True,
        stdin=sp.DEVNULL,
        stdout=sp.DEVNULL,
        stderr=sp.DEVNULL,
    )


def palette(n):
    return json.loads((b / n / "colors.json").read_text())


bg, card, a, gold, c, red, fg, sub, line, hi, inv = palette(cur)


def niri(name):
    return json.loads(get("niri", "msg", "-j", name))


def clip(data):
    if not data:
        return
    run(
        ["wl-copy", "--type", "text/plain;charset=utf-8"],
        input=data.encode(),
        check=True,
    )


def pick_color(img):
    from PIL import Image

    im = Image.open(io.BytesIO(img)).convert("RGB")
    return "#%02X%02X%02X" % im.getpixel((im.width // 2, im.height // 2))


def recognize(action, img):
    if action == "ocr":
        cmd = [
            "tesseract",
            "stdin",
            "stdout",
            "-l",
            "eng",
            "--psm",
            "6",
        ]
    else:
        cmd = ["zbarimg", "--quiet", "--raw", "-Sdisable", "-Sqrcode.enable", "-"]
    r = run(
        cmd,
        input=img,
        capture_output=True,
        timeout=32,
        env=dict(os.environ, OMP_THREAD_LIMIT="2"),
    )
    return r.stdout.decode(errors="replace").strip() if not r.returncode else ""


def capture(action):
    r = P("/usr")
    env = dict(os.environ)
    sel = run(
        [r / "bin/slurp", "-c", a] + (["-p"] if action == "color" else []),
        env=env,
        capture_output=True,
        text=True,
    )
    if sel.returncode:
        return
    img = sp.check_output(
        [r / "bin/grim", "-g", sel.stdout.strip(), "-t", "png", "-"], env=env
    )
    if action == "color":
        s = pick_color(img)
        p = store / "colors.json"
        history = json.loads(p.read_text()) if p.is_file() else []
        p.write_text(json.dumps(list(dict.fromkeys([s] + history))[:18]))
        clip(s)
        notify(s + "   ·   HEX copied")
        return
    text = recognize(action, img)
    if text:
        clip(text)
        notify("Text copied" if action == "ocr" else "QR code copied")
    else:
        notify("No text found" if action == "ocr" else "QR code not found")


def bindings():
    for path in ("config.kdl",):
        if not (h / ".config/niri" / path).is_file():
            continue
        txt = (
            (h / ".config/niri" / path)
            .read_text()
            .split("\nbinds {", 1)[-1]
            .split("\n}", 1)[0]
        )
        for key, cmd in re.findall(
            r"(?m)^\s*([A-Za-z0-9_+]+)[^\n{]*\{\s*(.*?)\s*;\s*\}", txt
        ):
            cat = next(
                (
                    v
                    for x, v in [
                        ("workspace", "Workspaces"),
                        ("monitor", "Displays"),
                        ("wpctl", "Audio"),
                        ("playerctl", "Audio"),
                        ("brightnessctl", "Brightness"),
                        ("aurora", "Aurora"),
                        ("spawn", "Launch"),
                        ("screenshot", "Screenshots"),
                        ("focus", "Focus"),
                        ("move", "Move"),
                        ("width", "Resize"),
                        ("height", "Resize"),
                    ]
                    if x in cmd
                ),
                "Windows & Session",
            )
            short = (
                cmd.replace(str(bin) + "/", "")
                .replace('"', "")
                .replace("spawn ", "")
                .replace("spawn-sh ", "")
            )
            yield key.replace("Mod+", "Super+"), short, cat


def command(m):
    if m == "orbit":
        os.execl(str(bin / "aurora-orbit"), "aurora-orbit", "center")
    if m in (
        "studio",
        "system",
        "pip",
        "record",
        "windows",
        "memo",
        "display",
        "history-style",
        "themes",
        "scratch",
        "scenes",
        "battery",
        "disks",
    ):
        os.execl(
            "/usr/bin/python",
            "python",
            str(b / "studio.py"),
            {"history-style": "history", "themes": "gallery"}.get(m, m),
        )
    if m in ("next", "prev") or m in themes:
        target = (
            m
            if m in themes
            else themes[(themes.index(cur) + (1 if m == "next" else -1)) % len(themes)]
        )
        if run([bin / "aurora-theme", target]).returncode:
            notify("Could not apply theme. Check Aurora.")
        return
    if m == "minimal":
        if run([bin / "aurora-theme", "minimal"]).returncode:
            notify("Could not switch modes")
        return
    if m in ("ocr", "qr", "color"):
        return capture(m)
    if m in ("yazi", "nvim"):
        os.chdir(h)
        os.execlp("foot", "foot", m)
    if m == "chrome":
        start("google-chrome-stable", (d / "index.html").as_uri())
        return
    if m == "mixer":
        run(["noctalia", "msg", "panel-open", "control-center", "audio"])
        return
    if m == "emoji":
        run(["noctalia", "msg", "panel-open", "launcher", "/emo"])
        return
    if m == "telegram":
        start("nautilus", "--select", str(d / (cur.title() + ".tdesktop-theme")))
        return
    if m == "history":
        run(["noctalia", "msg", "panel-open", "clipboard"])
        return
    show(m)


def show(m):
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("GtkLayerShell", "0.1")
    from gi.repository import Gtk as G, Gdk, GLib, GdkPixbuf, GtkLayerShell as L, Pango

    os.environ["GTK_THEME"] = "Adwaita:dark"
    shot = os.getenv("AURORA_PREVIEW")
    shelf = m == "shelf"
    full = m == "session"
    if m in ("menu", "gallery", "shelf", "session"):
        lock = open(P(os.environ["XDG_RUNTIME_DIR"]) / ("aurora-" + m + ".lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
    win = G.OffscreenWindow() if shot else G.Window()
    win.set_title("Aurora · " + cur.title())
    win.set_decorated(False)
    win.set_name("base")
    if not shot:
        L.init_for_window(win)
        L.set_namespace(win, "aurora-" + m)
        L.set_layer(win, L.Layer.TOP if shelf else L.Layer.OVERLAY)
        L.set_keyboard_mode(
            win,
            L.KeyboardMode.NONE if shelf or m == "hud" else L.KeyboardMode.ON_DEMAND,
        )
        L.set_exclusive_zone(win, -1)
        if shelf:
            for e, x in [(L.Edge.RIGHT, 24), (L.Edge.TOP, 68)]:
                L.set_anchor(win, e, True)
                L.set_margin(win, e, x)
        elif m == "hud":
            L.set_anchor(win, L.Edge.TOP, True)
            L.set_margin(win, L.Edge.TOP, 55)
        elif full:
            for e in [L.Edge.LEFT, L.Edge.RIGHT, L.Edge.TOP, L.Edge.BOTTOM]:
                L.set_anchor(win, e, True)
    rad = catalog[cur][1]
    css = G.CssProvider()
    css.load_from_data(
        f"""
 #base, #base * {{font-family:"Noto Sans"; color:{fg};font-size:14px; text-shadow:none; box-shadow:none;}}
 #base {{background:{bg};border:1px solid {line};}}
 #base button, #base entry {{background:{card};border:1px solid {line};padding:10px 15px;border-radius:{rad}px;}}
 #base button:hover,#base button:focus {{border-color:{a};background:{hi};}}
 #base button:active {{background:{line};}}
 #base .head {{font-size:25px;font-weight:800;letter-spacing:-.4px;}}
 #base .tag {{font-size:11px;color:{a};font-weight:bold;letter-spacing:1.6px;}}
 #base .hint {{font-size:13px;color:{sub};}}
 #base .key {{font-family:"JetBrainsMono Nerd Font";font-size:13px;color:{gold};font-weight:bold;}}
 #base .card {{padding:8px;}}
 #base button.current {{border-color:{a};background:{hi};}}
 #base .hero {{font-size:30px;color:{gold};}}
 #base .danger label {{color:{red};}}
 #base scrollbar slider {{background:{line};min-width:4px;}}
 #base list, #base row, #base viewport {{background:transparent;}}
 #base row:hover {{background:{card};}}
 """.encode()
    )
    G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 900)

    def box(horizontal=False, space=10):
        return G.Box(
            orientation=G.Orientation.HORIZONTAL
            if horizontal
            else G.Orientation.VERTICAL,
            spacing=space,
        )

    def add(parent, w, expand=False):
        parent.pack_start(w, expand, expand, 0)
        return w

    def cls(w, k):
        w.get_style_context().add_class(k)
        return w

    def lab(s, k="normal", limit=None):
        w = cls(G.Label(label=s, xalign=0), k)
        if limit:
            w.set_max_width_chars(limit)
            w.set_ellipsize(Pango.EllipsizeMode.END)
        return w

    def image(path, width, height):
        return G.Image.new_from_pixbuf(
            GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), width, height, True)
        )

    def close(*_):
        win.destroy()

    def go(act):
        close()
        if callable(act):
            act()
        else:
            start(bin / "aurora", act)

    def btn(text, act=None, style="normal"):
        w = cls(G.Button(), style)
        w.add(lab(text) if isinstance(text, str) else text)
        if act is not None:
            w.connect("clicked", lambda *_: go(act))
        return w

    def scroll(widget, w=720, ht=420):
        v = G.ScrolledWindow()
        v.set_policy(G.PolicyType.NEVER, G.PolicyType.AUTOMATIC)
        v.set_size_request(w, ht)
        v.add(widget)
        return v

    def icon(name):
        return G.Image.new_from_icon_name(
            name + "-symbolic"
            if G.IconTheme.get_default().has_icon(name + "-symbolic")
            else name,
            G.IconSize.LARGE_TOOLBAR,
        )

    win.connect("destroy", lambda *_: G.main_quit())
    win.connect(
        "key-press-event", lambda w, e: close() if e.keyval == Gdk.KEY_Escape else False
    )
    root = box(False, 18)
    root.set_border_width(24 if not shelf else 14)
    win.add(root)
    if full:
        root.set_valign(G.Align.CENTER)
        root.set_halign(G.Align.CENTER)
    titles = {
        "gallery": "Appearance",
        "menu": "Tools",
        "shelf": "Shelf",
        "keys": "Keyboard Shortcuts",
        "session": "Session",
        "hud": "Active Window",
        "colors": "Color Picker",
        "clip": "Clipboard",
        "apps": "Apps",
        "steam": "Steam Library",
    }
    head = add(root, box(True, 18))
    if not shelf:
        add(head, image(d / "mark.svg", 40, 40))
    col = add(head, box(False, 2), True)
    add(col, lab("AURORA   /   " + cur.upper(), "tag"))
    add(col, lab(titles[m], "head"))
    if m not in ("menu", "shelf", "session", "hud"):
        add(head, btn("Menu", "menu"))
    x = add(head, btn("✕"))
    x.connect("clicked", close)

    def grid(actions, cols):
        grid = G.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True)
        for j, (title, desc, ic, act) in enumerate(actions):
            row = box(True, 13)
            add(row, icon(ic))
            stack = add(row, box(False, 3), True)
            add(stack, lab(title))
            add(stack, lab(desc, "hint"))
            grid.attach(btn(row, act), j % cols, j // cols, 1, 1)
        add(root, grid)

    if m == "gallery":
        screen = Gdk.Screen.get_default()
        monitor = screen.get_display().get_monitor(0)
        geom = monitor.get_geometry()
        cols = (
            5
            if geom.width >= 1510 and geom.height >= 1060
            else 4
            if geom.width >= 1200
            else 3
            if geom.width >= 920
            else 2
        )
        gridbox = G.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        visible = 868 if cols == 5 else min(675, max(310, geom.height - 230))
        view = add(root, scroll(gridbox, cols * 282, visible))

        def focus_current():
            adj = view.get_vadjustment()
            adj.set_value(max(0, (themes.index(cur) // cols) * 315 - 18))
            return False

        GLib.idle_add(focus_current)
        for j, n in enumerate(themes):
            pal = palette(n)
            col = box(False, 9)
            add(col, image(b / n / "wallpaper.png", 248, 146))
            title = add(col, box(True))
            add(title, image(b / n / "mark.svg", 25, 25))
            add(title, lab(n.title(), "head"), True)
            add(title, lab("●" if n == cur else f"{j + 1:02}", "tag"))
            add(col, lab(catalog[n][0], "hint"))
            sw = add(col, box(True, 0))
            sw.set_homogeneous(True)
            for color in [pal[1], pal[2], pal[3], pal[4], pal[5]]:
                v = G.DrawingArea()
                v.set_size_request(20, 8)

                def draw(w, cr, color=color):
                    cr.set_source_rgb(*[v / 255 for v in bytes.fromhex(color[1:])])
                    cr.paint()

                v.connect("draw", draw)
                add(sw, v, True)
            term = lab("", "key")
            term.set_markup(
                f'<span foreground="{pal[2]}">❯ </span><span foreground="{pal[3]}">cd</span> <span foreground="{pal[6]}">~/Pictures</span>'
            )
            add(col, term)
            button = btn(col, n, "card")
            if n == cur:
                cls(button, "current")
            gridbox.attach(button, j % cols, j // cols, 1, 1)
        if cols == 5:
            guide = box(False, 11)
            guide.set_valign(G.Align.CENTER)
            guide.set_halign(G.Align.CENTER)
            add(guide, lab("AURORA    /    14", "tag"))
            add(guide, lab("Controls", "head"))
            add(guide, lab("aurora-theme toggle", "key"))
            add(guide, lab("Next theme", "hint"))
            add(guide, lab("aurora-theme minimal", "key"))
            add(guide, lab("Minimal mode", "hint"))
            gridbox.attach(guide, 4, 2, 1, 1)
        r = add(root, box(True))
        add(r, btn("Preview, favorites and span", "themes"), True)
        add(r, btn("Theme History", "history-style"))
        add(r, btn("Studio", "studio"))
    elif m == "menu":
        grid(
            [
                (
                    "Themes",
                    "Wallpaper gallery",
                    "preferences-desktop-wallpaper",
                    "gallery",
                ),
                ("Shelf", "Transfer files", "folder-download", "shelf"),
                ("Shortcuts", "Search commands", "input-keyboard", "keys"),
                ("Read text", "English", "edit-select-all", "ocr"),
                ("Scan QR", "Copy contents", "camera-photo", "qr"),
                ("Color Picker", "HEX, RGB and history", "color-select", "colors"),
                ("Window", "PID, CPU and memory", "utilities-system-monitor", "hud"),
                ("Mixer", "App volume", "audio-volume-high", "mixer"),
                ("Clipboard", "Text and images", "edit-paste", "clip"),
                ("Symbols", "Search emoji", "face-smile", "emoji"),
                ("Apps", "Editors and themes", "applications-system", "apps"),
                ("Session", "Power and lock", "system-shutdown", "session"),
            ],
            3,
        )
        add(root, btn("Orbit     /     Calendar, projects and notes", "orbit"))
        add(
            root,
            btn(
                "Studio     /     Displays, recording, modes, windows and maintenance",
                "studio",
                "current",
            ),
        )
        add(
            root,
            btn(
                "Restore full desktop"
                if (b / "minimal").exists()
                else "Compact desktop   ·   clock and three actions",
                "minimal",
            ),
        )
    elif m == "apps":
        grid(
            [
                ("Yazi", "Files and previews", "system-file-manager", "yazi"),
                ("Neovim", "Code editor", "accessories-text-editor", "nvim"),
                ("Chrome", "Start page", "google-chrome", "chrome"),
                ("Telegram", "Theme file to import", "telegram", "telegram"),
                (
                    "Obsidian",
                    "CSS for your vault",
                    "obsidian",
                    lambda: start("nautilus", "--select", str(d / "Aurora.css")),
                ),
                ("Steam", "Local library", "steam", "steam"),
            ],
            2,
        )
        add(
            root,
            btn(
                "Chrome   ·   Theme and new tab folders",
                lambda: start("nautilus", str(d)),
            ),
        )
        add(
            root,
            btn(
                "App theme setup guide",
                lambda: start("gio", "open", str(b / "Apps.txt")),
            ),
        )
    elif m == "steam":
        games = box()
        for folder in re.findall(
            r'"path"\s+"([^"]+)"',
            (h / ".local/share/Steam/steamapps/libraryfolders.vdf").read_text(),
        ):
            for f in (P(folder) / "steamapps").glob("appmanifest_*.acf"):
                appid = f.stem.split("_")[-1]
                if not appid.isdigit():
                    continue
                title = re.search(r'"name"\s+"([^"]+)"', f.read_text(errors="replace"))
                if title:
                    add(
                        games,
                        btn(
                            title[1][:56],
                            lambda appid=appid: start(
                                "steam", "steam://rungameid/" + appid
                            ),
                        ),
                    )
        if games.get_children():
            add(root, scroll(games, 480, 300))
        else:
            add(root, lab("No installed games found.", "hint"))
        add(root, btn("Open Steam", lambda: start("steam", "steam://open/games")))
    elif m == "keys":
        search = add(root, G.SearchEntry())
        search.set_placeholder_text("Shortcut, action or category…")
        rows = G.ListBox()
        rows.set_selection_mode(G.SelectionMode.NONE)
        for key, cmd, cat in sorted(bindings(), key=lambda x: x[2]):
            row = box(True)
            row.set_border_width(6)
            lbl = add(row, lab(key, "key"))
            lbl.set_size_request(265, -1)
            add(row, lab(cmd, "normal", 46), True)
            add(row, lab(cat, "hint"))
            row.set_tooltip_text(cmd)
            row.query = " ".join((key, cmd, cat)).lower()
            rows.add(row)
        add(root, scroll(rows, 865, 455))
        rows.set_filter_func(
            lambda row: all(
                word in row.get_child().query
                for word in search.get_text().lower().split()
            )
        )
        search.connect("search-changed", lambda *_: rows.invalidate_filter())
        search.grab_focus()
        add(
            root,
            lab(
                f"{len(rows.get_children())} shortcuts   ·   Super is the Windows key",
                "hint",
            ),
        )
    elif m == "hud":
        w = niri("focused-window")
        if not w or not w.get("pid"):
            add(root, lab("No active window with a PID."))
        else:
            pid = w["pid"]
            p = P("/proc") / str(pid)

            def ticks():
                return sum(
                    map(int, (p / "stat").read_text().rsplit(")", 1)[1].split()[11:13])
                )

            name = w.get("app_id") or (p / "comm").read_text().strip()
            stats = add(root, lab("Measuring…", "key"))
            add(root, lab(f"{name}    ·    PID {pid}", "hint", 46))
            old = ticks()
            now = time.monotonic()

            def update():
                try:
                    cpu = (
                        100
                        * (ticks() - old)
                        / os.sysconf("SC_CLK_TCK")
                        / (time.monotonic() - now)
                    )
                    ram = (
                        int(re.search(r"VmRSS:\s*(\d+)", (p / "status").read_text())[1])
                        / 1024
                    )
                    stats.set_text(f"CPU   {cpu:.1f} %     /     RAM   {ram:.0f} MiB")
                except OSError:
                    close()
                return False

            GLib.timeout_add(450, update)
        GLib.timeout_add(4400, close)
    elif m == "colors":
        add(root, btn("Pick a color on screen", "color"))
        path = store / "colors.json"
        colors = json.loads(path.read_text()) if path.exists() else []
        if not colors:
            add(root, lab("Pick a color to start a history.", "hint"))

        def copy(v):
            clip(v)
            notify("Copied")

        rows = box()
        for s in colors:
            row = add(rows, box(True))
            rgb = "rgb(" + ", ".join(map(str, bytes.fromhex(s[1:]))) + ")"
            dot = add(row, lab(""))
            dot.set_markup(f'<span foreground="{s}" size="20000">●</span>')
            add(row, btn(s, lambda s=s: copy(s)))
            add(row, btn(rgb, lambda rgb=rgb: copy(rgb)), True)
        if colors:
            add(root, scroll(rows, 380, min(370, 64 * len(colors))))
    elif m == "clip":
        types = (
            get("wl-paste", "--list-types").splitlines()
            if run(["wl-paste", "--list-types"], capture_output=True).returncode == 0
            else []
        )
        add(root, btn("Clipboard history", "history"))

        def save(image=False):
            import tempfile

            folder = h / ("Pictures" if image else "Documents")
            folder.mkdir(exist_ok=True)
            with tempfile.NamedTemporaryFile(
                prefix="Aurora-",
                suffix=".png" if image else ".txt",
                dir=folder,
                delete=False,
            ) as f:
                run(
                    ["wl-paste", "-n", "-t", "image/png" if image else "text"],
                    stdout=f,
                    check=True,
                )
            notify("Saved to " + f.name)

        if "image/png" in types:
            add(root, btn("Save PNG to Pictures", lambda: save(True)))
        if any(t.startswith("text/plain") for t in types):

            def transform(fn):
                text = sp.check_output(["wl-paste", "-n", "-t", "text"]).decode()
                if fn == "open":
                    if re.fullmatch(r"https?://[^\s]+", text.strip()):
                        start("gio", "open", text.strip())
                    else:
                        notify("No web link on the clipboard")
                else:
                    clip(fn(text))
                    notify("Text copied")

            for title, fn in [
                ("Open link", "open"),
                ("UPPERCASE", str.upper),
                ("lowercase", str.lower),
                ("Trim whitespace", lambda t: " ".join(t.split())),
            ]:
                add(root, btn(title, lambda fn=fn: transform(fn)))
            add(root, btn("Save text to Documents", lambda: save(False)))
    elif m == "shelf":
        add(root, lab("Drop files here, then drag them into another window.", "hint"))
        items = {}
        rows = box()
        area = add(root, scroll(rows, 360, 196))
        area.drag_dest_set(G.DestDefaults.ALL, [], Gdk.DragAction.COPY)
        area.drag_dest_add_uri_targets()
        allbutton = add(root, btn("Drag all"))
        allbutton.set_sensitive(False)

        def source(w, fn):
            w.drag_source_set(Gdk.ModifierType.BUTTON1_MASK, [], Gdk.DragAction.COPY)
            w.drag_source_add_uri_targets()
            w.connect("drag-data-get", lambda _, ctx, s, info, t: s.set_uris(fn()))

        source(allbutton, lambda: list(items))

        def remove(uri):
            items.pop(uri).destroy()
            allbutton.set_sensitive(bool(items))

        def receive(widget, ctx, x, y, data, info, t):
            from gi.repository import Gio

            for uri in data.get_uris() or []:
                f = Gio.File.new_for_uri(uri)
                if uri in items or not f.get_path():
                    continue
                row = add(rows, box(True))
                items[uri] = row
                handle = add(row, btn(lab(f.get_basename(), "normal", 29)), True)
                handle.set_tooltip_text(f.get_path())
                source(handle, lambda uri=uri: [uri])
                rem = add(row, btn("−"))
                rem.connect("clicked", lambda _, uri=uri: remove(uri))
            rows.show_all()
            allbutton.set_sensitive(bool(items))

        area.connect("drag-data-received", receive)
        add(root, lab("Closing the shelf leaves the originals untouched.", "hint"))
    elif m == "session":
        add(root, image(d / "sigil.svg", 330, 142))
        motto = add(
            root,
            lab(
                catalog[cur][2]
                + "    "
                + " ".join(cur.upper())
                + "    "
                + catalog[cur][2],
                "tag",
            ),
        )
        motto.set_xalign(0.5)
        row = add(root, box(True, 12))
        row.set_homogeneous(True)
        hint = lab("Hold for 1.5 seconds to confirm.", "hint")
        state = {"action": None, "p": 0, "tick": 0}

        def cancel(*_):
            if state["tick"]:
                GLib.source_remove(state["tick"])
            state.update(action=None, p=0, tick=0)
            dial.queue_draw()
            return False

        def press(_, e, act):
            if e.button != 1 or e.type != Gdk.EventType.BUTTON_PRESS:
                return False
            cancel()
            state.update(
                action=act, start=time.monotonic(), tick=GLib.timeout_add(24, advance)
            )
            return False

        def advance():
            state["p"] = min(1, (time.monotonic() - state["start"]) / 1.5)
            dial.queue_draw()
            if state["p"] < 1:
                return True
            act = state["action"]
            state["tick"] = 0
            close()
            if not shot:
                start("noctalia", "msg", "session", act)
            return False

        for title, ic, act in [
            ("Lock", "system-lock-screen", "lock"),
            ("Sleep", "appointment-soon", "lock-and-suspend"),
            ("Log out", "system-log-out", "logout"),
            ("Restart", "system-reboot", "reboot"),
            ("Shut down", "system-shutdown", "shutdown"),
        ]:
            col = box()
            col.set_border_width(14)
            add(
                col,
                G.Image.new_from_icon_name(
                    ic + "-symbolic"
                    if G.IconTheme.get_default().has_icon(ic + "-symbolic")
                    else ic,
                    G.IconSize.DIALOG,
                ),
            )
            lbl = add(col, lab(title))
            lbl.set_xalign(0.5)
            w = add(
                row, btn(col, style="danger" if act == "shutdown" else "normal"), True
            )
            w.connect("button-press-event", press, act)
            w.connect("button-release-event", cancel)
            w.connect("leave-notify-event", cancel)
            w.connect("grab-broken-event", cancel)
        dial = add(root, G.DrawingArea())
        dial.set_size_request(72, 72)

        def draw(w, cr):
            for color, p in [
                (line, 1),
                (red if state["action"] == "shutdown" else gold, state["p"]),
            ]:
                cr.set_line_width(4)
                cr.set_source_rgb(*[v / 255 for v in bytes.fromhex(color[1:])])
                cr.arc(
                    w.get_allocated_width() / 2,
                    36,
                    26,
                    -math.pi / 2,
                    2 * math.pi * p - math.pi / 2,
                )
                cr.stroke()

        dial.connect("draw", draw)
        hint.set_xalign(0.5)
        add(root, hint)
    if shot:

        def save_shot():
            win.get_pixbuf().savev(shot, "png", [], [])
            close()
            return False

        GLib.timeout_add(450, save_shot)
    win.show_all()
    G.main()


if __name__ == "__main__":
    try:
        command(sys.argv[1] if len(sys.argv) > 1 else "menu")
    except Exception:
        if not os.getenv("AURORA_PREVIEW"):
            notify("Action failed. Check the Aurora log.")
        raise
