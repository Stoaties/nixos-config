#!/usr/bin/env bash
# Installs the hypr-rice dotfiles into ~/.config (backs up anything it replaces).
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.config"
BACKUP="$HOME/.config/rice-backup-$(date +%Y%m%d-%H%M%S)"
DIRS=(hypr waybar eww kitty rofi themer keybinds)

echo "==> Installing hypr-rice into $DEST"
mkdir -p "$DEST" "$BACKUP"

for d in "${DIRS[@]}"; do
    if [ -e "$DEST/$d" ]; then
        cp -r "$DEST/$d" "$BACKUP/" && echo "    backed up existing $d"
        rm -rf "$DEST/$d"
    fi
    cp -r "$REPO/config/$d" "$DEST/$d"
done
echo "    previous configs saved to $BACKUP"

# portability: rewrite hard-coded /home/stoat paths to your home dir
if [ "$HOME" != "/home/stoat" ]; then
    grep -rIl "/home/stoat" "$DEST"/hypr "$DEST"/waybar "$DEST"/eww "$DEST"/kitty "$DEST"/rofi "$DEST"/themer "$DEST"/keybinds 2>/dev/null \
        | xargs -r sed -i "s#/home/stoat#$HOME#g"
    echo "    rewrote /home/stoat -> $HOME"
fi

# executable bits
find "$DEST"/eww "$DEST"/themer "$DEST"/hypr "$DEST"/keybinds -type f \( -name "*.sh" -o -name "*.py" \) -exec chmod +x {} \; 2>/dev/null || true

# default wallpaper
mkdir -p "$HOME/Pictures"
[ -f "$REPO/wallpapers/wallpaper_orange.jpg" ] && cp -n "$REPO/wallpapers/wallpaper_orange.jpg" "$HOME/Pictures/" || true

# secret templates (never overwrite real ones)
[ -f "$DEST/eww/ha.env" ]   || cp "$DEST/eww/ha.env.example"   "$DEST/eww/ha.env"
[ -f "$DEST/eww/gcal.env" ] || cp "$DEST/eww/gcal.env.example" "$DEST/eww/gcal.env"

cat <<EOF

==> Done. Backup: $BACKUP

Next steps:
  1. System packages + options — see nixos/ (REQUIRED: security.pam.services.hyprlock),
     then: sudo nixos-rebuild switch
     (or, imperatively:  nix profile install nixpkgs#{eww,waybar,rofi-wayland,dunst,\\
      hyprlock,hyprpaper,mpvpaper,cava,mpv,playerctl,kitty} )
  2. Fill in tokens for the optional panels:
       ~/.config/eww/ha.env     (Home Assistant)
       ~/.config/eww/gcal.env   (Google Calendar) then run eww/scripts/gcal_auth.py
  3. Log into Hyprland, or reload:
       hyprctl reload; pkill waybar; (waybar &); eww reload

Theme editor:  Super+T   |   Control center:  Super+Tab   |   Keybinds:  Super+H
EOF
