# Shell and application profiles

[Home](../README.md) · [Installation](install.md) · [Gallery](gallery.md)

## Try a themed terminal

The installer keeps the account shell and existing application configs intact. Launch a new Foot window from within Niri.

```sh
theme="$HOME/.local/share/aurora-local/active"
foot -c "$theme/foot/foot.ini"
```

Run `aurora-shell` from an existing terminal to try Aurora Zsh. Use `exit` to return. The launcher scopes `ZDOTDIR` to Aurora. It keeps Zsh history under `~/.local/state/aurora-shell`. Running shells pick up a theme or mode change at the next prompt. Reopen applications to reload styles that were read at startup.

| Input | Effect |
|---|---|
| `shell-mode` | Show the current palette and mode |
| `shell-mode eco` | Native one-line prompt, Zsh history and no automatic Git or runtime lookups |
| `shell-mode full` | Starship prompt, local Atuin recording and duration notifications for long commands |
| `ah` | Search the command guide and place a selection in the edit buffer |
| `shell-keys` | Display editing shortcuts |
| Tab · Right | Complete a command · accept a suggestion |
| Up / Down | Search history by substring |
| Ctrl+R | Search Zsh history in Eco or Atuin history in Full |
| Ctrl+T | Insert a file or directory using fd and fzf |

For Full and the optional command-line tools on Manjaro, install the packages you need.

```sh
sudo pacman -S --needed starship atuin zoxide fd bat eza ripgrep git-delta \
  fastfetch lazygit btop yazi neovim
```

Optional fuzzy Tab completion loads `~/.local/share/fzf-tab/fzf-tab.zsh` if present. Review the [fzf-tab source](https://github.com/Aloxaf/fzf-tab) before installing it there. Standard Zsh completion works without it. The shell profile also supports an existing NVM installation.

## Application colors

`~/.local/share/aurora-local/active` points to the selected theme. Use this link for an integration that follows changes, or replace `active` with a theme name to pin a palette. Keep backups of application profiles. Only link files into **unused** destinations.

```sh
theme="$HOME/.local/share/aurora-local/active"
fastfetch --config "$theme/fastfetch/config.jsonc"
nvim -u "$theme/init.lua"
alacritty --config-file "$theme/alacritty.toml" -e "$HOME/.local/bin/aurora-shell"
```

| Application | Setup |
|---|---|
| GTK 3 and 4 | Import the matching `gtk-3.0/gtk.css` or `gtk-4.0/gtk.css` using its absolute file URI at the top of your GTK stylesheet. Restart the affected apps. |
| Thunar | Use the GTK styles above. To assign a custom folder icon, run `aurora-orbit category "$HOME/Documents" code`. Other options are `art`, `archive` and `clear`. |
| Yazi | Link `theme.toml` to `~/.config/yazi/theme.toml`. |
| Zathura | Link `zathura/zathurarc` to `~/.config/zathura/zathurarc`. |
| LazyGit and LazyDocker | Merge the color sections from `lazygit.yml` and `lazydocker.yml` into their respective configuration files. |
| Fish | Review `fish/config.fish` before sourcing. The sample expects Starship, zoxide, fzf, eza and Fastfetch. |
| Obsidian | Copy `Aurora.css` to the vault's `.obsidian/snippets` folder and enable it under Appearance. |
| Telegram Desktop | Open `aurora menu` → Apps → Telegram and import the generated theme file. |

### Firefox

Use a separate profile to test browser chrome. Open `about:support`, locate the profile directory and quit Firefox. In its `chrome` directory, place `userChrome.css`, `userContent.css` and `wallpaper.png` together. Link all three to their counterparts under `active` to follow theme switches. Enable `toolkit.legacyUserProfileCustomizations.stylesheets` in `about:config` and restart Firefox. Browser updates may require CSS changes. Set the home page to the file URI of `active/index.html` if desired. Remove the files and revert the preference to undo.

### Chromium

In a browser that permits unpacked extensions, review `chrome-tab` and `chrome-theme` in the installed theme directory. Load the folder you want from the extensions page in developer mode. The former supplies a new tab page, the latter supplies browser colors. Reload after switching themes. The search form sends submitted queries to DuckDuckGo.

## Optional desktop tools

| Feature | Programs |
|---|---|
| Screenshots, color picking and annotation | grim, slurp, wl-clipboard, python-pillow, satty |
| OCR and QR decoding | tesseract, tesseract-data-eng, zbar |
| Recording | wf-recorder, PipeWire tools, systemd user session |
| Folder selection, file previews and storage | zenity, nautilus, imv, zathura, udisks2 |
| Project shortcuts | git, lazygit and optional VS Code |
| Hardware indicators | NetworkManager, BlueZ, standard Linux sensors and optional NVIDIA utilities |

Some actions require the corresponding app and device. An empty reading can mean the sensor is unavailable. Aurora does not install drivers or change CPU power limits.
