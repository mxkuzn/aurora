"""Install in disposable homes with no access to the running compositor."""

import json, os, subprocess as sp, sys, tempfile, tomllib
from pathlib import Path

src = Path(__file__).resolve().parents[1]


def check_bar(cfg):
    bar = cfg["bar"]["default"]
    assert bar["position"] == "top" and bar["auto_hide"] is False
    assert bar["end"][:2] == ["cpu", "ram"]
    for key, stat in [("cpu", "cpu_usage"), ("ram", "ram_used")]:
        widget = cfg["widget"][key]
        assert widget["type"] == "sysmon" and widget["stat"] == stat
        assert widget["custom_label"] == key.upper()
        assert widget["show_value"] and widget["label_show_units"]
        assert not widget.get("peek", False)
    monitor = cfg["system"]["monitor"]
    assert monitor["cpu_poll_seconds"] == monitor["memory_poll_seconds"] == 5


def check_notifications(appearance):
    import re

    # Check every layer rule that matches the actual Noctalia toast namespace.
    matching = []
    for block in re.findall(r"(?ms)^layer-rule \{(.*?)^\}", appearance):
        patterns = re.findall(r'match namespace="([^"]+)"', block)
        if any(re.search(expr, "noctalia-notification") for expr in patterns):
            matching.append(block)
    rules = "\n".join(matching)
    assert "blur false" in rules and "blur true" not in rules
    assert "xray true" not in rules and 'block-out-from "screencast"' in rules


def test(dual):
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp)
        env = dict(
            PATH=os.environ["PATH"],
            HOME=tmp,
            LANG="C.UTF-8",
            XDG_RUNTIME_DIR=tmp,
            TERM="xterm-256color",
        )

        def run(*cmd, ok=True):
            r = sp.run(cmd, env=env, cwd=h, text=True, capture_output=True, timeout=50)
            if (r.returncode == 0) != ok:
                raise RuntimeError(f"{cmd} {r.stdout} {r.stderr}")
            return r

        args = [sys.executable, "-B", src / "install.py", "--primary", "DP-1"]
        if dual:
            args += ["--secondary", "DP-2", "--native"]
        run(*args)
        assert not list(h.iterdir())
        run(*args, "--apply")
        base = h / ".local/share/aurora-local"
        conf = h / ".config/noctalia/config.toml"
        assert (base / "panels.py").is_file()
        assert (base / "panel-fonts.conf").is_file()
        before = conf.read_bytes()
        run(*args, "--apply", ok=False)
        assert conf.read_bytes() == before
        cmd = h / ".local/bin/aurora-theme"
        for mode in ["compact", "full"]:
            run(cmd, mode)
            for d in sorted((src / "themes").iterdir()):
                run(cmd, d.name)
                assert (base / "active").resolve() == base / d.name
                cfg = tomllib.loads(conf.read_text())
                check_bar(cfg)
                widgets = cfg["desktop_widgets"]
                assert len(widgets["widget_order"]) == (
                    2 if mode == "compact" else 4
                ) * (2 if dual else 1)
                for k in ("desktop_widgets", "lockscreen_widgets"):
                    group = cfg[k]
                    assert all(key in group["widget"] for key in group["widget_order"])
                    assert {w["output"] for w in group["widget"].values()} == (
                        {"DP-1", "DP-2"} if dual else {"DP-1"}
                    )
                assert not cfg["weather"]["enabled"]
                assert not (h / ".config/niri/config.kdl").exists()
                appearance = (h / ".config/niri/aurora-local.kdl").read_text()
                assert "binds {" not in appearance
                assert appearance.count("custom-shader") == 2
                check_notifications(appearance)
                state = tomllib.loads(
                    (h / ".local/state/noctalia/settings.toml").read_text()
                )
                assert all(
                    Path(mon["path"]).is_file()
                    for mon in state["wallpaper"]["monitors"].values()
                )
                run("foot", "-C", "-c", base / "active/foot/foot.ini")
                if mode == "compact":
                    r = run(
                        h / ".local/bin/aurora-shell",
                        "-c",
                        '_au_prompt; print -r -- "$AU_THEME $AU_MODE"',
                    )
                    assert d.name + " eco" in r.stdout and not r.stderr, (
                        r.stdout,
                        r.stderr,
                    )
            print("Dual" if dual else "Single", mode, "OK", flush=True)
        for mode in ["focus", "game", "normal"]:
            run(cmd, mode)
            check_notifications((h / ".config/niri/aurora-local.kdl").read_text())
            check_bar(tomllib.loads(conf.read_text()))
        assert json.loads(run(cmd, "status").stdout)["options"]["mode"] == "normal"
        (base / "thorn/noctalia.toml").write_text("invalid [")
        before = conf.read_bytes()
        run(cmd, "thorn", ok=False)
        assert (
            conf.read_bytes() == before and (base / "active").resolve().name == "vesper"
        )

        run(sys.executable, src / "retire.py")
        assert base.is_dir()
        run(sys.executable, src / "retire.py", "--apply")
        assert not base.exists() and not conf.exists()
        assert (
            next(h.glob("aurora-backup-*/.config/noctalia/config.toml")).read_bytes()
            == before
        )


if __name__ == "__main__":
    test(False)
    test(True)
