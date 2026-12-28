"""Offline release checks. Run after staging, then scan the committed history separately."""

import hashlib
import json, re, struct, subprocess as sp, tomllib, unicodedata, xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser

root = Path(__file__).resolve().parents[1]


def check(ok, path):
    if not ok:
        raise ValueError(f"Check failed for {path}")


def english(text):
    return all("CYRILLIC" not in unicodedata.name(ch, "") for ch in set(text))


def png(data, path):
    check(data[:8] == b"\x89PNG\r\n\x1a\n", path)
    i = 8
    while i < len(data):
        size = struct.unpack(">I", data[i : i + 4])[0]
        tag = data[i + 4 : i + 8]
        check(
            tag
            in {
                b"IHDR",
                b"IDAT",
                b"IEND",
                b"PLTE",
                b"tRNS",
                b"gAMA",
                b"sRGB",
                b"cHRM",
                b"bKGD",
                b"pHYs",
            },
            path,
        )
        i += size + 12
    check(i == len(data) and tag == b"IEND", path)


def main():
    files = (
        sp.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")[:-1]
    )
    check("docs/thorn.mp4" in files, "walkthrough")
    count = 0
    for name in files:
        path = root / name
        check(not path.is_symlink() and english(name), path)
        data = path.read_bytes()
        if name == "docs/thorn.mp4":
            # Only the reviewed, silent screen recording belongs in this release.
            expected = "292b92c49046ad596cfde8fc7abe6634a9d843123c74dd4b2becc95e0f2a1201"
            check(hashlib.sha256(data).hexdigest() == expected, path)
            continue
        if name.endswith(".png"):
            png(data, path)
            count += 1
            continue
        t = data.decode("utf-8")
        check(english(t) and "\0" not in t, path)
        check(
            not re.search(
                r"\\u0[45][0-9a-f]{2}|/home/[\w.-]+|/run/user/\d+|/run/media/\w+|(?i:\b(?:latitude|longitude)\s*=)",
                t,
            ),
            path,
        )
        if path.suffix == ".toml":
            tomllib.loads(t)
        if path.suffix in (".json", ".jsonc"):
            json.loads(t)
        if path.suffix == ".svg":
            ET.fromstring(t)
        if path.suffix == ".py":
            compile(t, name, "exec")
        if path.suffix == ".html":
            HTMLParser().feed(t)
        if path.suffix in (".zsh", ".zshrc") or path.name == ".zshrc":
            sp.run(["zsh", "-n", path], check=True)
        if path.suffix == ".kdl":
            check(
                not re.search(r"(?m)^\s*(binds|input|output|spawn-at-startup)\b", t),
                path,
            )
    themes = list((root / "themes").iterdir())
    check(len(themes) == 14, "theme count")
    for d in themes:
        check((root / "docs/screenshots/desktops" / (d.name + ".png")).is_file(), d)
        check((root / "shell/themes" / d.name / "palette.zsh").is_file(), d)
        for f in [
            "wallpaper.png",
            "companion.png",
            "palette.json",
            "aurora.kdl",
            "noctalia.toml",
        ]:
            check((d / f).is_file(), d)
    for doc in root.rglob("*.md"):
        for href in re.findall(r'\]\(([^)]+)\)|src="([^"]+)"', doc.read_text()):
            link = "".join(href).split("#")[0]
            if link and not link.startswith("https://"):
                check((doc.parent / link).exists(), link)
    print(len(files), "tracked files checked, including", count, "PNG files")


if __name__ == "__main__":
    main()
