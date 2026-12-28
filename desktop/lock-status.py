"""Output only aggregate connection state and charge, never identifiers."""

import json, subprocess, pathlib


def command(*args):
    try:
        return subprocess.check_output(
            args, timeout=1.5, text=True, stderr=subprocess.DEVNULL
        )
    except (OSError, subprocess.SubprocessError):
        return None


active = command("/usr/bin/nmcli", "-t", "-f", "TYPE", "connection", "show", "--active")
vpn = bool(set((active or "").splitlines()) & {"vpn", "wireguard", "tun"})
for path in pathlib.Path("/sys/class/net").glob("*"):
    if path.name.startswith(("tun", "wg", "tailscale", "proton", "nordlynx", "ppp")):
        try:
            vpn |= bool(int((path / "flags").read_text(), 16) & 1)
        except (OSError, ValueError):
            pass
bt = "—"
response = command(
    "/usr/bin/busctl",
    "--system",
    "--json=short",
    "call",
    "org.bluez",
    "/",
    "org.freedesktop.DBus.ObjectManager",
    "GetManagedObjects",
)
if response:
    devices = [
        o
        for o in json.loads(response)["data"][0].values()
        if o.get("org.bluez.Device1", {}).get("Connected", {}).get("data")
    ]
    charges = [
        o.get("org.bluez.Battery1", {}).get("Percentage", {}).get("data")
        for o in devices
    ]
    levels = [x for x in charges if isinstance(x, int) and 0 <= x <= 100]
    bt = "none" if not devices else ("linked" if not levels else str(min(levels)) + "%")
print(
    json.dumps(
        {"vpn": "on" if vpn else ("off" if active is not None else "—"), "bt": bt}
    )
)
