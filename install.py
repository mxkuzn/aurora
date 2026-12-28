"""Install Aurora in a fresh user profile. No privilege escalation or network access."""

import argparse, json, os, re, shutil, subprocess as sp, sys, tomllib, zipfile
from pathlib import Path

sys.dont_write_bytecode = True
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "desktop"))
import manage as m
from catalog import themes

home = m.h
base = m.b
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--apply", action="store_true", help="write files after checking for conflicts"
)
parser.add_argument(
    "--primary", required=True, help="connector name from niri msg outputs"
)
parser.add_argument("--secondary", help="optional second connector")
parser.add_argument("--theme", choices=themes, default="thorn")
parser.add_argument(
    "--full",
    action="store_true",
    help="start with desktop decorations and the full toolbar",
)
parser.add_argument(
    "--native",
    action="store_true",
    help="build optional mouse and PiP helpers and install disabled user units",
)
args = parser.parse_args()
outputs = [args.primary] + ([args.secondary] if args.secondary else [])
if len(set(outputs)) != len(outputs) or any(
    not re.fullmatch("[a-zA-Z0-9_-]{1,40}", name) for name in outputs
):
    parser.error(
        "Use distinct connector names with letters, digits, hyphens or underscores."
    )
if (
    os.geteuid() == 0
    or not re.fullmatch("/[a-zA-Z0-9_./-]+", str(home))
    or home.resolve() != home
):
    parser.error(
        "Use an unprivileged account and an absolute home path without spaces or symlinks."
    )
for key, path in [
    ("XDG_CONFIG_HOME", ".config"),
    ("XDG_DATA_HOME", ".local/share"),
    ("XDG_STATE_HOME", ".local/state"),
]:
    if os.environ.get(key) and Path(os.environ[key]) != home / path:
        parser.error("This installer expects the default XDG directories.")


def render(s):
    return (
        s.replace("@PRIMARY@", args.primary)
        .replace("@SECONDARY@", args.secondary or "UNUSED")
        .replace("@HOME@", str(home))
    )


def single_screen(text):
    for name in ("lockscreen_widgets", "desktop_widgets"):
        config = tomllib.loads(text)[name]
        drop = {
            k for k, v in config["widget"].items() if v.get("output") == "@SECONDARY@"
        }
        order = config["widget_order"]
        text = text.replace(
            json.dumps(order), json.dumps([k for k in order if k not in drop])
        )
        for k in drop:
            text = re.sub(
                r"(?ms)^\["
                + name
                + r'\.widget\."'
                + re.escape(k)
                + r'"(?:\.settings)?\]\n.*?(?=^\[|\Z)',
                "",
                text,
            )
        assert set(tomllib.loads(text)[name]["widget_order"]) <= set(
            tomllib.loads(text)[name]["widget"]
        )
    return text


bin_dir = home / ".local/bin"
apps = home / ".local/share/applications"
plugins = home / ".local/share/noctalia/plugins"
palettes = home / ".config/noctalia/palettes"
units = home / ".config/systemd/user"
launchers = {
    name: 'exec /usr/bin/python -B "$HOME/.local/share/aurora-local/'
    + script
    + '.py" "$@"'
    for name, script in [
        ("aurora", "desk"),
        ("aurora-theme", "manage"),
        ("aurora-tools", "tools"),
        ("aurora-orbit", "orbit"),
    ]
}
launchers["aurora-thunar"] = 'exec thunar "$@"'
launchers["aurora-shell"] = (
    'export ZDOTDIR="$HOME/.local/share/aurora-local/shell"\nexec /usr/bin/zsh -i "$@"'
)
entries = {
    "aurora": ("Aurora", "aurora menu"),
    "aurora-gallery": ("Aurora Themes", "aurora gallery"),
    "aurora-thunar": ("Aurora Files", "aurora-thunar"),
}
targets = [
    base,
    home / m.ak,
    home / m.nc,
    home / m.state,
    home / ".local/state/aurora-local",
]
targets += [plugins / k for k in ["shortcuts", "lockinfo"]] + [
    palettes / (m.palette(n) + ".json") for n in themes
]
targets += [bin_dir / k for k in launchers] + [apps / (k + ".desktop") for k in entries]
if args.native:
    targets += [units / p.name for p in (root / "systemd").iterdir()]
failed = False
for path in targets:
    if (
        path.exists()
        or path.is_symlink()
        or any(p.is_symlink() or (p.exists() and not p.is_dir()) for p in path.parents)
    ):
        print("Conflict:", path)
        failed = True
for command in ["noctalia", "niri", "foot", "zsh", "tmux", "fzf", "thunar"] + (
    ["cc"] if args.native else []
):
    if not shutil.which(command):
        print("Missing:", command)
        failed = True
for name in [
    "zsh-autosuggestions",
    "zsh-syntax-highlighting",
    "zsh-history-substring-search",
]:
    if not Path(f"/usr/share/zsh/plugins/{name}/{name}.zsh").is_file():
        print("Missing:", name)
        failed = True
if failed:
    sys.exit("Preflight failed. No files written.")
print(
    "Ready for",
    args.theme,
    "on",
    ", ".join(outputs),
    "with",
    len(targets),
    "managed paths.",
)
if not args.apply:
    sys.exit(0)
created = []


def reserve(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() or path.is_symlink():
        raise FileExistsError(path)
    created.append(path)


def create(path, text):
    reserve(path)
    with path.open("x") as out:
        out.write(text)


try:
    reserve(base)
    base.mkdir()
    for p in (root / "desktop").iterdir():
        if p.is_file():
            shutil.copyfile(p, base / p.name)
    shutil.copytree(root / "shell", base / "shell")
    for p in (base / "shell/bin").iterdir():
        p.chmod(0o700)
    for n in themes:
        d = base / n
        shutil.copytree(root / "themes" / n, d)
        for p in [d / "noctalia.toml", d / "foot/foot.ini"]:
            text = p.read_text()
            if not args.secondary and p.name == "noctalia.toml":
                text = single_screen(text)
            p.write_text(render(text))
        (d / "wall").write_text(str(d / "wallpaper.png"))
        for dst in ["chrome-tab/wall.png"]:
            os.link(d / "wallpaper.png", d / dst)
        with zipfile.ZipFile(d / (n.title() + ".tdesktop-theme"), "w") as archive:
            archive.write(d / "colors.tdesktop-theme", "colors.tdesktop-theme")
        create(palettes / (m.palette(n) + ".json"), (d / "palette.json").read_text())
    for k in ["shortcuts", "lockinfo"]:
        reserve(plugins / k)
        shutil.copytree(root / "plugins" / k, plugins / k)
    for name, command in launchers.items():
        create(bin_dir / name, "#!/bin/sh\n" + command + "\n")
        (bin_dir / name).chmod(0o700)
    for name, (title, command) in entries.items():
        create(
            apps / (name + ".desktop"),
            f"[Desktop Entry]\nType=Application\nName={title}\nExec={bin_dir}/{command}\nIcon={base}/active/mark.svg\nCategories=Utility;\n",
        )
    if args.native:
        (base / "pip-follow").mkdir()
        src = root / "native"
        sp.run(
            ["cc", "-O2", src / "pip.c", "-ljson-c", "-o", base / "pip-follow/pip"],
            check=True,
        )
        sp.run(
            [
                "cc",
                "-O2",
                "-I",
                src,
                "-x",
                "c",
                "-",
                src / "layer.c",
                src / "xdg.c",
                "-lwayland-client",
                "-lm",
                "-o",
                base / "aurora-edge",
            ],
            input=render((src / "edge.c").read_text()),
            text=True,
            check=True,
        )
        for p in (root / "systemd").iterdir():
            create(units / p.name, p.read_text())
    for p in [
        home / m.ak,
        home / m.nc,
        home / m.state,
        home / ".local/state/aurora-local",
    ]:
        reserve(p)
    (home / ".local/state/aurora-local").mkdir()
    m.put(base / "outputs.json", json.dumps(outputs))
    m.put(
        base / "installed.json",
        json.dumps([str(p.relative_to(home)) for p in targets], indent=2),
    )
    m.adjust(target=args.theme, first=True, compact=not args.full)
except BaseException:
    for p in reversed(created):
        if p.is_symlink() or p.is_file():
            p.unlink()
        elif p.is_dir():
            shutil.rmtree(p)
    raise
print("Installed. See docs/install.md to connect Niri and start Noctalia.")
