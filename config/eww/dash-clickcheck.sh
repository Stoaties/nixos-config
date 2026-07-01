#!/usr/bin/env bash
# Runs on every left click (Hyprland bindn, non-consuming). If the control
# center is open and the click landed outside its rect, close it.
FLAG=/tmp/dash_open
[ -s "$FLAG" ] || exit 0
export PATH="$HOME/.nix-profile/bin:$PATH"

read -r x y w h < "$FLAG"
[ -n "$h" ] || exit 0

pos=$(hyprctl cursorpos 2>/dev/null)   # "x, y"
cx=${pos%%,*}; cy=${pos##*,}
cx=${cx//[!0-9-]/}; cy=${cy//[!0-9-]/}
[ -n "$cx" ] && [ -n "$cy" ] || exit 0

if [ "$cx" -lt "$x" ] || [ "$cx" -gt "$((x + w))" ] || \
   [ "$cy" -lt "$y" ] || [ "$cy" -gt "$((y + h))" ]; then
    eww close dashboard
    rm -f "$FLAG"
fi
