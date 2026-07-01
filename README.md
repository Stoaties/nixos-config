# hypr-rice

A Gruvbox-orange **Hyprland** rice for NixOS — Waybar, a slide-in **eww control center**,
a themed **hyprlock**, and a keyboard-driven **theme editor** that recolors the whole
system (and swaps wallpaper + background music) on the fly.

> ⚠️ Built and tested on **NixOS** with a dual-monitor AMD desktop. Paths assume the
> username `stoat`; `install.sh` rewrites them to your `$HOME` automatically.

## Highlights

- **Hyprland** + **Waybar** (floating Gruvbox bar with a live system-info tooltip).
- **eww control center** (`Super+Tab`) — slides in niri-style, with panels for:
  music + an ASCII audio visualizer (cava), calendar (Google), hardware, Home Assistant
  lights, a to-do list, notifications, a power menu, a bean tracker, and a **theme switcher**.
- **themer** (`Super+T`) — a curses TUI to change wallpaper (image/gif), background music,
  and colors (live hex swatches), saved as switchable **theme profiles**. Applying a theme
  regenerates the colors for Hyprland, Waybar, eww, kitty, hyprlock **and rofi** at once.
- **hyprlock** + **rofi** (with app icons) themed to match.

## Install

```bash
git clone https://github.com/Stoaties/nixos-config.git
cd nixos-config
./install.sh          # copies configs to ~/.config (backs up existing)
```

Then:

1. **System packages & options** — see [`nixos/`](nixos/). Merge the reference into your
   NixOS config and `sudo nixos-rebuild switch`. The critical line:
   ```nix
   security.pam.services.hyprlock = { };   # without it, the lock screen crashes
   ```
2. **Secrets** (optional panels) — fill in:
   - `~/.config/eww/ha.env` — Home Assistant URL + long-lived token (lights panel)
   - `~/.config/eww/gcal.env` — Google OAuth client, then run
     `python3 ~/.config/eww/scripts/gcal_auth.py` (calendar panel)
3. Log into Hyprland (or reload: `hyprctl reload; pkill waybar; waybar &; eww reload`).

Not on NixOS? The desktop configs still work — just install the equivalent packages
(hyprland, waybar, rofi, dunst, hyprlock, hyprpaper, mpvpaper, eww, cava, mpv, playerctl,
kitty, JetBrainsMono Nerd Font, Font Awesome) your distro's way.

## Keybinds (a few)

| Key | Action |
|-----|--------|
| `Super+Tab` | Control center (slide-in) |
| `Super+T`   | Theme editor (TUI) |
| `Super+Space` | App launcher (rofi) |
| `Super+I`   | System-monitor pane |
| `Super+Q`   | Terminal (kitty) |

## Layout

```
config/
  hypr/      Hyprland, hyprlock, hyprpaper (+ generated theme.conf, hyprlock-colors.conf)
  waybar/    bar config + style (+ generated theme.css)
  eww/       control-center widgets, scripts (secrets are .example only)
  kitty/     terminal + current-theme.conf
  rofi/      launcher config/theme (+ generated colors.rasi)
  themer/    the theme editor app + theme profiles
wallpapers/  default wallpaper
nixos/       reference module + notes for the system config
```

## Theming

`Super+T` opens the editor. Colors live in `~/.config/themer/themes/*.json`; applying
one runs `themer/core.py`, which regenerates the color files every config sources and
reloads Waybar/eww/Hyprland. Switch themes from the control center's **THEMES** panel too.

Secrets (`ha.env`, `gcal.env`, `gcal_token.json`) are git-ignored — never committed.
