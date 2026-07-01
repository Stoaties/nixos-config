#!/usr/bin/env bash
# Toggle a floating system-monitor pane (btop in kitty) on a hidden
# special workspace, so it shows/hides instantly instead of relaunching.

CLASS="sysmon"
WS="special:sysmon"

if hyprctl clients -j | grep -q "\"class\": \"$CLASS\""; then
    # Window already exists -> just toggle the special workspace visibility
    hyprctl dispatch togglespecialworkspace sysmon
else
    # Spawn it silently onto the special workspace, then reveal
    hyprctl dispatch exec "[workspace $WS silent] kitty --class $CLASS -e btop"
    for _ in $(seq 1 40); do
        hyprctl clients -j | grep -q "\"class\": \"$CLASS\"" && break
        sleep 0.05
    done
    hyprctl dispatch togglespecialworkspace sysmon
fi
