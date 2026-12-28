<div align="center">
  <img src="themes/thorn/mark.svg" width="72" alt="">
  <h1>Aurora</h1>
  <p>Fourteen dark desktops for <strong>Niri + Noctalia</strong>. One palette from the lock screen to the prompt.</p>
  <p><a href="docs/gallery.md">Explore the themes</a> · <a href="docs/install.md">Installation</a> · <a href="docs/apps.md">Shell and apps</a> · <a href="docs/privacy.md">Privacy</a></p>
</div>

![Thorn in compact mode with a violet raven and three desktop actions](docs/screenshots/compact.png)

**Thorn** opens with a clock and three actions. From left to right, open a terminal, browse files or bring up Tools. Move to the top edge to reveal the bar. Right-click the Orbit icon for Noctalia controls.

| [Hadal](themes/hadal) | [Static](themes/static) | [Malachite](themes/malachite) |
|:---:|:---:|:---:|
| ![Hadal](docs/screenshots/desktops/hadal.png) | ![Static](docs/screenshots/desktops/static.png) | ![Malachite](docs/screenshots/desktops/malachite.png) |

[See all 14 desktops, companion wallpapers and radial menus →](docs/gallery.md)

## Start here

Use a **fresh user profile** with a working Niri session. The release was tested with Niri 26.04 and Noctalia 5.8.0. Install the [required packages](docs/install.md#requirements) first. The installer refuses conflicting files and leaves your keyboard layouts, compositor bindings and login shell alone.

```sh
git clone https://github.com/mxkuzn/aurora.git
cd aurora
niri msg outputs
python install.py --primary DP-1
```

Replace `DP-1` with your connector. The last command checks the installation without writing files. [Continue with installation and activation](docs/install.md#install). For a second display, add `--secondary eDP-1` with the appropriate name.

## Pick the amount of detail

| Compact · default | Full · optional |
|:---:|:---:|
| ![Compact clock on the companion screen](docs/screenshots/compact-side.png) | ![Full desktop with frame, date, seven shortcuts and top bar](docs/screenshots/full.png) |
| `aurora-theme compact` | `aurora-theme full` |

Each theme includes two wallpapers, a custom mark, a digital lock screen, window rules, terminal colors and a Zsh prompt. Compact hides the bar between uses and removes the frame and date. Full adds the illustrated frame, date and seven contextual actions. Both use the same keyboard layout. Noctalia handles Do Not Disturb and idle controls. Aurora does not toggle them when you change themes.

| Task | Command |
|---|---|
| Browse themes or switch directly | `aurora gallery` · `aurora-theme hadal` |
| Choose paired, mirrored or spanning backgrounds | `aurora themes` |
| Show a distraction-free desktop or restore widgets | `aurora-theme focus` · `aurora-theme normal` |
| Disable Niri animations for games | `aurora-theme game` |
| Open the terminal profile | `aurora-shell` |
| Change prompt modes inside Aurora Zsh | `shell-mode eco` · `shell-mode full` |
| Inspect the current profile or validate every theme | `aurora-theme status` · `aurora-theme check` |

## Tools on demand

| Orbit | Studio |
|:---:|:---:|
| ![Orbit shortcuts](docs/screenshots/orbit.png) | ![Studio layout controls](docs/screenshots/studio.png) |
| Calendar, projects, notes and Noctalia controls | Displays, layouts, recording and theme history |

<details>
<summary>More screenshots and commands</summary>

| Tools · `aurora menu` | Wheel · `aurora-orbit wheel` |
|:---:|:---:|
| ![Tools](docs/screenshots/menu.png) | ![Radial shortcuts](docs/screenshots/wheel.png) |

Use `aurora-orbit calendar` for local tasks and `aurora-orbit project` to select a Git working tree.

![Local calendar](docs/screenshots/calendar.png)

</details>

## What's in the tree

- [Themes](themes) contain the source assets and templates. [Shell](shell) holds the Zsh configuration and per-theme Starship and tmux profiles.
- [Desktop](desktop) contains the theme manager and GTK tools. [Plugins](plugins) provide Noctalia widgets.
- [Native helpers](native) and [user units](systemd) are optional. No extra service starts at install time.
- [Tests](tests) cover disposable installs, switches, recovery and release hygiene.

Read the [operating limits and removal instructions](docs/install.md#removal) before installing on a daily driver. Bootloader, splash and login-manager changes are outside this user-profile release.
