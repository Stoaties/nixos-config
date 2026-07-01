#!/usr/bin/env bash
# Toggle the control center. Exclusive layer -> opening it reserves the right
# edge and tiled windows shift left (niri-style). A flag file holds its on-screen
# rect so the click-outside watcher (dash-clickcheck.sh) can dismiss it.
export PATH="$HOME/.nix-profile/bin:$PATH"
FLAG=/tmp/dash_open

if ! eww ping >/dev/null 2>&1; then
    eww daemon >/dev/null 2>&1
    for _ in $(seq 1 50); do eww ping >/dev/null 2>&1 && break; sleep 0.1; done
fi

if eww active-windows 2>/dev/null | grep -q 'dashboard'; then
    eww close dashboard
    rm -f "$FLAG"
else
    eww open dashboard
    # record the dashboard's screen rect for click-outside detection
    rect=""
    for _ in $(seq 1 25); do
        rect=$(hyprctl layers -j 2>/dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin)
for mon, info in d.items():
    for lvl in info["levels"].values():
        for l in lvl:
            if l.get("namespace") == "gtk-layer-shell" and l["w"] > 300:
                print(l["x"], l["y"], l["w"], l["h"]); sys.exit()')
        [ -n "$rect" ] && break
        sleep 0.05
    done
    echo "$rect" > "$FLAG"
fi
