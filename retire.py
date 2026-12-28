"""Move one Aurora installation to a private backup. Preview by default."""

import argparse, json, os, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "desktop"))
from catalog import themes

os.umask(0o077)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
home = Path.home()
base = home / ".local/share/aurora-local"
allowed = {
    ".local/share/aurora-local",
    ".local/state/aurora-local",
    ".config/niri/aurora-local.kdl",
    ".config/noctalia/config.toml",
    ".local/state/noctalia/settings.toml",
}
allowed.update(".local/share/noctalia/plugins/" + k for k in ["shortcuts", "lockinfo"])
allowed.update(
    ".config/noctalia/palettes/"
    + ("Amethyst" if n == "static" else n.title())
    + ".json"
    for n in themes
)
allowed.update(
    ".local/bin/aurora" + suffix
    for suffix in ("", "-theme", "-shell", "-thunar", "-orbit", "-tools")
)
allowed.update(
    ".local/share/applications/aurora" + suffix + ".desktop"
    for suffix in ("", "-gallery", "-thunar")
)
units = {
    ".config/systemd/user/aurora-" + s
    for s in ("light.timer", "light.service", "pip.service", "crest.service")
}
manifest = base / "installed.json"
if os.geteuid() == 0 or not manifest.is_file() or manifest.is_symlink():
    sys.exit("A user installation with a manifest is required.")
paths = json.loads(manifest.read_text())
if set(paths) not in (allowed, allowed | units) or len(set(paths)) != len(paths):
    sys.exit("Unexpected manifest. No changes made.")
for name in paths:
    p = home / name
    if (
        p.is_symlink()
        or p.resolve() != p
        or not p.exists()
        or p.stat().st_dev != home.stat().st_dev
    ):
        sys.exit(f"Check this path manually before proceeding: {name}")
    print(name)
if not args.apply:
    sys.exit(0)
backup = Path(tempfile.mkdtemp(prefix="aurora-backup-", dir=home))
print("Backup:", backup)
moved = []
try:
    for name in paths:
        dst = backup / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        (home / name).rename(dst)
        moved.append(name)
except BaseException:
    for name in reversed(moved):
        (backup / name).rename(home / name)
    raise
