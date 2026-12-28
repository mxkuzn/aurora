#!/usr/bin/python
import sys, os, json, subprocess as sp, calendar, time, datetime, shutil
from pathlib import Path as P

h = P.home()
theme = (h / ".local/share/aurora-local/current").read_text().strip()
accent = json.loads(
    (h / ".local/share/aurora-local" / theme / "colors.json").read_text()
)[2]


def run(*a, **kw):
    return sp.run(a, **kw)


def get(*a):
    return sp.check_output(a, text=True).strip()


def niri(what):
    return json.loads(get("niri", "msg", "-j", what))


def terminal(app, *args):
    os.execlp(
        "foot",
        "foot",
        "-c",
        str(h / ".local/share/aurora-local/active/foot/foot.ini"),
        "-a",
        app,
        *args,
    )


def pick(items, prompt):
    r = run(
        "noctalia",
        "dmenu",
        "-p",
        prompt,
        input="\n".join(items) + "\n",
        text=True,
        stdout=sp.PIPE,
    )
    if r.returncode:
        sys.exit(0)
    return r.stdout.rstrip("\n")


def preview(f):
    f = str(P(f).absolute())
    mime = get("file", "--mime-type", "-b", "--", f)
    if mime.startswith("image/"):
        os.execlp("imv-wayland", "imv-wayland", f)
    if mime == "application/pdf":
        os.execlp("zathura", "zathura", f)
    if mime.startswith("text/") or mime in [
        "application/json",
        "application/xml",
        "application/javascript",
    ]:
        terminal("aurora-info", "bat", "--paging=always", "--", f)
    run("thunar", "--select", f)


def net():
    return [
        sum(
            int(p.read_text())
            for p in P("/sys/class/net").glob("*/statistics/" + k + "_bytes")
            if p.parts[-3] != "lo"
        )
        for k in ["rx", "tx"]
    ]


def cpu():
    a = list(map(int, P("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return sum(a), a[3] + a[4]


def info():
    import locale

    locale.setlocale(locale.LC_TIME, "en_GB.UTF-8")
    d = datetime.date.today()
    g = "\033[1;38;2;" + ";".join(map(str, bytes.fromhex(accent[1:]))) + "m"
    r = "\033[0m"
    a, b = cpu()
    ni = net()
    start = time.monotonic()
    print(
        g
        + "  ✦  "
        + theme.upper()
        + "    /    "
        + d.strftime("%A, %d %B").upper()
        + r
        + "\n"
    )
    up = int(float(P("/proc/uptime").read_text().split()[0])) // 60
    mm = {
        l.split(":")[0]: int(l.split()[1])
        for l in P("/proc/meminfo").read_text().splitlines()
        if l.startswith(("MemTotal:", "MemAvailable:"))
    }
    disk = shutil.disk_usage("/")
    cal = calendar.TextCalendar().formatmonth(d.year, d.month).splitlines()
    time.sleep(0.36)
    a2, b2 = cpu()
    n = [max(0, (v - u) / (time.monotonic() - start) / 1024) for u, v in zip(ni, net())]
    stats = [
        f"Uptime     {up // 60} h {up % 60} min",
        f"CPU         {100 * (1 - (b2 - b) / max(1, a2 - a)):.1f} %",
        f"RAM         {(mm['MemTotal'] - mm['MemAvailable']) // 1024} MiB",
        f"Disk        {disk.free / 2**30:.1f} GiB free",
        f"Download       {n[0]:.1f} KiB/s",
        f"Upload      {n[1]:.1f} KiB/s",
        f"Kernel        {os.uname().release}",
    ]
    for i in range(max(len(cal), len(stats))):
        line = (cal[i] if i < len(cal) else "").ljust(24)
        if i == 2 + next(
            j
            for j, w in enumerate(calendar.monthcalendar(d.year, d.month))
            if d.day in w
        ):
            pos = d.weekday() * 3
            line = line[:pos] + g + line[pos : pos + 2] + r + line[pos + 2 :]
        print("  " + line + "   " + (stats[i] if i < len(stats) else ""))
    print(g + "\n  WINDOWS" + r)
    wins = [w for w in niri("windows") if w.get("app_id") != "aurora-info"][:8]
    for i, w in enumerate(wins):
        title = "".join(c for c in str(w.get("title")) if c.isprintable())
        print("  " + str(i + 1) + "   " + title[:49])
    if not wins:
        print("  No open windows")
    print("\n  Enter — close     R — refresh    1…8 — switch")
    ans = input("  ").strip()
    if ans.lower() == "r":
        os.execv(sys.executable, [sys.executable, __file__, "show"])
    if ans in [str(j + 1) for j in range(len(wins))]:
        run(
            "niri",
            "msg",
            "action",
            "focus-window",
            "--id",
            str(wins[int(ans) - 1]["id"]),
        )


mode = sys.argv[1]
if mode == "show":
    print("\033[2J\033[H", end="")
    info()
elif mode in ("drop", "info"):
    app = "aurora-" + mode
    w = next((x for x in niri("windows") if x.get("app_id") == app), None)
    if w:
        if w["is_focused"]:
            run("niri", "msg", "action", "close-window", "--id", str(w["id"]))
        else:
            run("niri", "msg", "action", "focus-window", "--id", str(w["id"]))
    elif mode == "drop":
        terminal(
            app,
            "tmux",
            "-L",
            "aurora-local",
            "-f",
            str(h / ".local/share/aurora-local/tmux.conf"),
            "new-session",
            "-A",
            "-s",
            "aurora",
            str(h / ".local/bin/aurora-shell"),
        )
    else:
        terminal(app, str(h / ".local/bin/aurora-tools"), "show")
elif mode == "files":
    os.chdir(h)
    files = get(
        "fd",
        "-t",
        "f",
        "--max-results",
        "6000",
        "--color",
        "never",
        "--exclude",
        "node_modules",
        "--exclude",
        "target",
        "--exclude",
        "flutter",
        "--exclude",
        "Android",
        "--exclude",
        "go",
        "--exclude",
        "build",
    ).splitlines()
    entries = {
        P(f).name + "\t" + str(P(f).parent): f
        for f in files
        if "\t" not in f and P(f).is_file()
    }
    if not entries:
        run("notify-send", "Aurora", "No visible files in your home folder.")
        sys.exit()
    f = entries.get(pick(entries, "Files   ·   search by name or folder"))
    if not f:
        sys.exit()
    choices = ["Open", "Preview", "Show in folder", "Copy path"]
    choice = pick(choices, P(f).name)
    if choice == choices[0]:
        run("gio", "open", str(P(f).absolute()))
    elif choice == choices[1]:
        preview(f)
    elif choice == choices[2]:
        run("thunar", "--select", str(P(f).absolute()))
    elif choice == choices[3]:
        run("wl-copy", str(P(f).absolute()))
elif mode == "preview":
    preview(sys.argv[2])
elif mode == "capture":
    out = h / "Pictures/Screenshots"
    out.mkdir(parents=True, exist_ok=True)
    s = run("slurp", "-c", accent, capture_output=True, text=True)
    if s.returncode:
        sys.exit()
    img = sp.check_output(["grim", "-g", s.stdout.strip(), "-t", "ppm", "-"])
    run(
        "satty",
        "--filename",
        "-",
        "--output-filename",
        str(out / "%Y-%m-%d_%H-%M-%S.png"),
        "--copy-command",
        "wl-copy",
        input=img,
    )
elif mode == "note":
    f = h / "Documents/Aurora-Notes.md"
    f.parent.mkdir(exist_ok=True)
    f.touch(exist_ok=True)
    run("mousepad", f)
