# Privacy and release checks

[Home](../README.md) · [Installation](install.md)

## What ships

The release contains selected source files, generated themes, local plugins and anonymous previews. No VM, browser profile, shell database, message history, private calendar, weather location or prebuilt helper executable is needed. The installer renders paths and connector names locally. Weather and Noctalia telemetry are disabled in the supplied templates.

Most wallpapers were generated for Aurora. Vesper, Pulsar and Taiga use new geometric primary artwork in this edition. The companion illustrations were generated separately. Desktop captures use an isolated headless Wayland session with Noctalia. GTK previews use offscreen windows. The captures show sample dates, hardware indicators and workspace numbers. The headless compositor used for screenshots was Sway. Niri rules were validated independently. The [Thorn walkthrough](thorn.mp4) records an isolated Sway session with a fresh Aurora profile. English captions and gold click markers were added afterward. The file has one video track and no audio.

## Local data

- Zsh history and optional Atuin records remain under `~/.local/state/aurora-shell`. The supplied Atuin config disables automatic sync, update checks and the daemon. History filters are best effort. Keep secrets out of command lines.
- Tools can access the clipboard, local files, windows and screen contents when invoked. The optional PiP helper subscribes to Niri events and watches the screenshot directory. Recording and OCR are user actions.
- Project selections, calendar entries, display choices and theme history can contain personal details. Keep `~/.local/state/aurora-local` and the installed profile private. Notes use `~/Documents/Aurora-Notes.md`.
- The lock widgets can display hardware usage, charge and connection state on the second screen. Review the theme's lock widget list before using it in a shared space.
- The installer has no download step. Independent apps, browser searches and Noctalia's own plugin sources can use the network. A theme is not a network sandbox.

## Repeat the checks

Run from a clean Git checkout with the dependencies in the [install guide](install.md). The smoke suite also requires the native build packages. It creates temporary home directories, checks both display counts, both desktop layouts, the visible bar and its resource meters, runs the configuration validators, checks Zsh startup and exercises a failed switch and retirement.

```sh
python tests/audit.py
python tests/smoke.py
git diff --check
gitleaks dir . --redact
gitleaks git . --redact
```

The offline audit checks tracked text, language, PNG chunk types, file formats and documentation links. The audit also checks the walkthrough against its reviewed SHA-256 digest. Review new screenshots, video frames and media metadata before updating that digest. Automated scans can miss sensitive content. Never copy your installed home directory into a release.

## Credits and permissions

Aurora integrates [Niri](https://github.com/niri-wm/niri), [Noctalia](https://github.com/noctalia-dev/noctalia), [Zsh](https://www.zsh.org/), [Starship](https://starship.rs/) and [Atuin](https://atuin.sh/). Applications and fonts are installed separately. The Wayland protocol bindings in `native` retain their upstream copyright and permission notices. No blanket license is declared for the rest of the repository.
