<div align="center">
  <img src="themes/thorn/mark.svg" width="72" alt="">
  <h1>Aurora</h1>
  <p>Fourteen dark desktops for <strong>Niri + Noctalia</strong>. One palette from the lock screen to the prompt.</p>
  <p><a href="docs/gallery.md">Explore the themes</a> · <a href="docs/install.md">Installation</a> · <a href="docs/apps.md">Shell and apps</a> · <a href="docs/privacy.md">Privacy</a></p>
</div>

![Thorn in compact mode with a violet raven and three desktop actions](docs/screenshots/compact.png)

**[Watch the Thorn walkthrough · 37 seconds · 1080p](https://raw.githubusercontent.com/mxkuzn/aurora/main/docs/thorn.mp4)**

Follow the gold click markers from Tools to the theme gallery and Studio. Switch to Full, open the calendar and find Orbit on the top bar. [MP4 in this checkout](docs/thorn.mp4)

**Thorn** opens in Compact mode. The three shortcuts under the clock open a terminal, the file manager and Tools. Click the planet on the top bar to open Orbit, or right-click it for Noctalia controls.

The bar stays visible in both layouts. Noctalia shows CPU usage as a percentage and memory in use in GiB, refreshed every five seconds. The meters use the built-in system monitor.

<p align="center"><img src="docs/screenshots/meters.png" width="270" alt="CPU usage and memory in use on the Thorn bar"></p>

| [Hadal](themes/hadal) | [Static](themes/static) | [Malachite](themes/malachite) |
|:---:|:---:|:---:|
| ![Hadal](docs/screenshots/desktops/hadal.png) | ![Static](docs/screenshots/desktops/static.png) | ![Malachite](docs/screenshots/desktops/malachite.png) |

[See all 14 desktops, companion wallpapers and radial menus →](docs/gallery.md)

[Rendering benchmarks and the notification fix](docs/rendering.md) cover all fourteen themes.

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
| ![Compact clock and three shortcuts](docs/screenshots/compact.png) | ![Full desktop with frame, date, seven shortcuts and top bar](docs/screenshots/full.png) |
| `aurora-theme compact` | `aurora-theme full` |

Compact keeps the desktop to a clock and three actions. Full adds an illustrated frame, a date and seven shortcuts. Switch layouts from the bottom of Tools or use the commands above. Noctalia manages Do Not Disturb and idle controls independently of the theme.

Each theme includes two wallpapers, a custom mark, a digital lock screen, window rules, terminal colors and a Zsh prompt. Open [Theme Settings](docs/screenshots/theme-settings.png) to pair two displays or apply a palette without changing the wallpaper.

| Task | Command |
|---|---|
| Browse themes or switch directly | `aurora gallery` · `aurora-theme hadal` |
| Choose paired, mirrored or spanning backgrounds | `aurora themes` |
| Show a distraction-free desktop or restore widgets | `aurora-theme focus` · `aurora-theme normal` |
| Disable Niri animations for games | `aurora-theme game` |
| Open the terminal profile | `aurora-shell` |
| Change prompt modes inside Aurora Zsh | `shell-mode eco` · `shell-mode full` |
| Inspect the current profile or validate every theme | `aurora-theme status` · `aurora-theme check` |

## Panels on demand

**Tools** groups everyday actions by task. Use the header to jump to **Studio** for display settings, recording and window management. Both panels pick up the active palette when opened.

| Tools · `aurora menu` | Studio · `aurora studio` |
|:---:|:---:|
| ![Tools with workspace and utility actions](docs/screenshots/menu.png) | ![Studio with Normal, Focus and Game modes](docs/screenshots/studio.png) |

| Orbit · `aurora-orbit center` | Wheel · `aurora-orbit wheel` |
|:---:|:---:|
| ![Orbit shortcuts and Noctalia controls](docs/screenshots/orbit.png) | ![Radial shortcuts](docs/screenshots/wheel.png) |

<details>
<summary>Theme gallery, display pairing and calendar</summary>

Open `aurora gallery` to browse the fourteen desktops.

![Appearance gallery with theme colors and emblems](docs/screenshots/gallery.png)

| Theme Settings · `aurora themes` | Calendar · `aurora-orbit calendar` |
|:---:|:---:|
| ![Wallpaper pairing and palette controls](docs/screenshots/theme-settings.png) | ![Local calendar and tasks](docs/screenshots/calendar.png) |

Use `aurora-orbit project` to select a Git working tree.

</details>

## What's in the tree

- [Themes](themes) contain the source assets and templates. [Shell](shell) holds the Zsh configuration and per-theme Starship and tmux profiles.
- [Desktop](desktop) contains the theme manager and GTK tools. [Plugins](plugins) provide Noctalia widgets.
- [Native helpers](native) and [user units](systemd) are optional. No extra service starts at install time.
- [Tests](tests) cover disposable installs, switches, recovery and release hygiene.

Read the [operating limits and removal instructions](docs/install.md#removal) before installing on a daily driver. Bootloader, splash and login-manager changes are outside this user-profile release.
