#!/usr/bin/env bash
# Toggle the control center (non-exclusive overlay layer floating over content).
# A flag file holds its on-screen rect so the click-outside watcher
# (dash-clickcheck.sh) can dismiss it.
#
# Open-vs-close is decided from `hyprctl layers` (compositor ground truth), NOT
# `eww active-windows` -- the latter goes empty when the daemon wedges, which
# made every press re-open instead of close (stuck open).
export PATH="$HOME/.nix-profile/bin:$PATH"
FLAG=/tmp/dash_open

ping() { eww ping >/dev/null 2>&1; }

# dashboard is the only gtk-layer-shell surface wider than 300px (sysmon/bean are smaller)
layer_open() {
    hyprctl layers -j 2>/dev/null | python3 -c '
import json,sys
d=json.load(sys.stdin)
for i in d.values():
    for lvl in i["levels"].values():
        for l in lvl:
            if l.get("namespace")=="gtk-layer-shell" and l["w"]>300: sys.exit(0)
sys.exit(1)'
}

read_rect() {
    hyprctl layers -j 2>/dev/null | python3 -c '
import json,sys
d=json.load(sys.stdin)
for i in d.values():
    for lvl in i["levels"].values():
        for l in lvl:
            if l.get("namespace")=="gtk-layer-shell" and l["w"]>300:
                print(l["x"],l["y"],l["w"],l["h"]); sys.exit()'
}

restart_daemon() {
    # NOTE: on NixOS the eww binary's process name is `.eww-wrapped`, so
    # `pkill -x eww` matches NOTHING -- always match the full cmdline (-f).
    pkill -9 -f 'eww/scripts/viz.sh'   2>/dev/null
    pkill -9 -f 'eww/scripts/media.sh' 2>/dev/null
    pkill -9 -f 'eww open'             2>/dev/null
    pkill -9 -f 'eww daemon'           2>/dev/null
    for p in $(pgrep -f 'eww daemon\|eww open'); do kill -9 "$p" 2>/dev/null; done
    rm -f "$FLAG"
    sleep 0.4
    eww daemon >/dev/null 2>&1
    for _ in $(seq 1 50); do ping && break; sleep 0.1; done
}

open_dash() {
    pkill -9 -f 'eww open' 2>/dev/null          # reap stale/hung clients
    timeout 4 eww open dashboard
    for _ in $(seq 1 20); do layer_open && break; sleep 0.05; done
    if ! layer_open; then                       # open hung/failed -> daemon wedged
        restart_daemon
        timeout 4 eww open dashboard
    fi
    read_rect > "$FLAG"
}

close_dash() {
    timeout 3 eww close dashboard || restart_daemon
    rm -f "$FLAG"
    for _ in $(seq 1 20); do layer_open || exit 0; sleep 0.05; done
    restart_daemon                              # layer still up after ~1s -> force it down
}

ping || restart_daemon

if layer_open; then
    close_dash
else
    open_dash
fi
