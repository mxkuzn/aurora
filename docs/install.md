# Installation and removal

[Home](../README.md) · [Gallery](gallery.md) · [Shell and apps](apps.md)

## Requirements

Aurora targets a Linux user session on Wayland with systemd. The tested host used Manjaro, Niri 26.04, Noctalia 5.8.0 with plugin API 57, Python 3.14 and the default XDG paths. Python 3.11 or newer is required for `tomllib`. Other compositor and plugin versions need separate testing.

Start with an unprivileged user, a working Niri session and an unused Noctalia profile. Run the installer before launching Noctalia for the first time. The installer expects an absolute home directory without spaces, symlinked parents or special characters. Reserve roughly 200 MiB for a checkout and installation, plus packages and caches.

On Manjaro with current package databases, install the following from the distribution repositories. Package availability can vary by distribution. Verify that `noctalia --version` reports the intended shell before proceeding.

```sh
sudo pacman -S --needed git python niri noctalia foot thunar tmux fzf zsh \
  python-gobject python-cairo gtk3 gtk-layer-shell libnotify wl-clipboard \
  zsh-autosuggestions zsh-syntax-highlighting zsh-history-substring-search \
  ttf-jetbrains-mono-nerd inter-font
```

Install Cinzel for the display clock. The GTK panels use the Tabler font and icon map shipped with Noctalia under `/usr/share/noctalia/assets/fonts`. If every button shows the same fallback icon, check for `noctalia-tabler.ttf` and `tabler.json` in that directory. Font fallback can change the spacing. The [app guide](apps.md) lists optional tools. Check the installed versions and connector names.

```sh
niri --version
noctalia --version
python --version
niri msg outputs
```

## Install

1. Clone the repository and review `install.py`. Stop any running Noctalia instance in the target session before applying. Leave the installer unprivileged.
2. Use the connector names from Niri. A laptop with one screen might use only `--primary eDP-1`. Omit `--secondary` on a single screen.
3. Preview the operation, then repeat with `--apply`.

```sh
git clone https://github.com/mxkuzn/aurora.git
cd aurora
python install.py --primary DP-1 --secondary eDP-1 --theme thorn
python install.py --primary DP-1 --secondary eDP-1 --theme thorn --apply
```

The default desktop is Compact and the default Zsh prompt is Eco. Add `--full` for the decorated desktop. Add `--native` to both commands to build the optional helpers. The preflight checks managed paths, selected commands and Zsh plugins. It cannot verify every optional application.

**A conflict stops installation.** Keep an existing profile intact by trying Aurora in a new account. Noctalia's config, settings, palettes, plugins and the Aurora directories are managed as a set. A theme switch rewrites the generated Noctalia config and Niri include. Keep personal rules in your main Niri config. Back up changes before upgrading.

## Activate

Add `~/.local/bin` to your shell's PATH if needed. For the current terminal, use `export PATH="$HOME/.local/bin:$PATH"`. Review `~/.config/niri/aurora-local.kdl`. Add the following top-level lines once to `~/.config/niri/config.kdl`. Skip the startup line if your session already starts Noctalia.

```kdl
include "aurora-local.kdl"
spawn-at-startup "noctalia"
```

Validate your complete Niri configuration. Resolve any overlap with your existing layout or animation blocks before restarting. You can remove the include to use Aurora without the Niri effects.

```sh
niri validate
aurora-theme check
```

Start `noctalia` once in a terminal for the current session, or log out and back in. Complete any first-run setup and keep the custom palette. Use an English session locale for English system dates. The project does not change your system locale, lock timeout or keyboard layouts. Test locking and unlocking in the new account before relying on it.

## Verify the desktop

After launching Noctalia, check that the top bar shows **CPU** in percent and **RAM** in GiB. Open `aurora menu` and choose **Switch to full**. The frame, date and extra actions should appear. Choose **Switch to compact** to return. The bar remains visible in both layouts, including Focus and Game modes.

Run `aurora-theme check` to validate the installed theme configurations. The command leaves the active theme in place.

## Optional helpers

Install `gcc`, `json-c` and `wayland` before using `--native`. The installer builds local executables and writes disabled systemd user units. Choose only the ones you want. Run `systemctl --user daemon-reload` first.

| User unit | Purpose |
|---|---|
| `aurora-light.timer` | Updates the frame at 06, 09, 18 and 22 local time. Useful with Full. |
| `aurora-crest.service` | Makes the emblem interactive in Full. Left-click for the wheel, right-click for Tools, middle-click to change density, scroll to switch themes. |
| `aurora-pip.service` | Follows Niri workspace changes for English PiP window titles. Also handles screenshot previews, workspace recovery after reconnects, package change checks and opt-in adaptive gaps and game mode. |

```sh
systemctl --user daemon-reload
systemctl --user enable --now aurora-pip.service
```

For the emblem, switch to Full first. Disable the emblem unit if you plan to start future sessions in Compact. The optional helpers expect the Wayland and Niri session environment in the user service manager. For troubleshooting, use `systemctl --user status aurora-pip.service`.

## Troubleshooting

- **Missing widgets** — Compare `niri msg outputs` to `~/.local/share/aurora-local/outputs.json`. The installer renders one or two named outputs. A connector change requires regenerating the profile. The artwork was designed for 16∶9 screens.
- **No palette change** — Run `aurora-theme status` and `noctalia msg config-reload`. Check whether a separate wallpaper or theme service is running.
- **No terminal on click** — Verify `foot`, `tmux` and `zsh`. Try `aurora-tools drop` from a Niri terminal. A second click hides the focused terminal while its tmux session remains available.
- **Unexpected layout** — Run `aurora-theme normal`, then `aurora-theme compact`. Use `aurora history-style` to revisit an earlier appearance.
- **Existing installation** — There is no in-place upgrade. Use the removal procedure and keep the backup until the new version is working.

## Removal

Remove the lines you added to Niri, any optional app symlinks or imports, and any PATH entry you added solely for Aurora. Stop Noctalia and exit Aurora terminals. Disable only the optional units you enabled.

```sh
systemctl --user disable --now aurora-pip.service aurora-light.timer aurora-crest.service
```

From the same checkout, preview the paths before moving them to a private backup directory under your home.

```sh
python retire.py
python retire.py --apply
systemctl --user daemon-reload
niri validate
```

The script checks its allowlist against `~/.local/share/aurora-local/installed.json`. It moves the managed paths, including Noctalia settings and Aurora's local calendar, into `~/aurora-backup-*`. It refuses missing or symlinked targets. The backup may contain personal data. Keep it private. Independent shell history, screenshots, recordings, documents and Noctalia caches stay in place. Restore any earlier dotfiles from your own backup.
