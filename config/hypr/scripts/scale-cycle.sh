#!/usr/bin/env bash
# Step the focused monitor's scale through a list of presets.
# Usage: scale-cycle.sh up|down
#
# Keeps the monitor's current mode and position, changing only the scale, so
# multi-monitor layouts survive. Runtime only: hyprland.conf still holds the
# boot default, so a reload or reboot returns to that.

set -euo pipefail

STEPS="1.0 1.25 1.5"

case "${1:-}" in
    up | down) DIR="$1" ;;
    *)
        echo "usage: ${0##*/} up|down" >&2
        exit 1
        ;;
esac

# Pull name / mode / position / scale out of the focused monitor's block.
read -r NAME MODE POS SCALE < <(
    hyprctl monitors | awk '
        /^Monitor /           { name=$2; mode=""; pos=""; scale=""; foc=0 }
        /^\t[0-9]+x[0-9]+@/   { mode=$1; pos=$3 }
        /^\tscale:/           { scale=$2 }
        /^\tfocused: yes/     { foc=1 }
        /^[[:space:]]*$/      { if (foc && name != "") { print name, mode, pos, scale; exit } }
    '
)

if [[ -z ${NAME:-} || -z ${SCALE:-} ]]; then
    notify-send -a Hyprland "Scale" "Could not read the focused monitor"
    exit 1
fi

# Snap the reported scale (e.g. "1.00") to the nearest preset, then step from it.
NEXT=$(awk -v steps="$STEPS" -v cur="$SCALE" -v dir="$DIR" 'BEGIN {
    n = split(steps, a, " ")
    best = 1; bd = 1e9
    for (i = 1; i <= n; i++) {
        d = a[i] - cur; if (d < 0) d = -d
        if (d < bd) { bd = d; best = i }
    }
    i = (dir == "up") ? best + 1 : best - 1
    if (i < 1) i = 1
    if (i > n) i = n
    print a[i]
}')

if [[ $NEXT == "$(awk -v s="$SCALE" 'BEGIN{printf "%g", s}')" ]]; then
    notify-send -a Hyprland -t 1200 "Scale" "$NAME already at ${NEXT}x (end of range)"
    exit 0
fi

hyprctl keyword monitor "$NAME,$MODE,$POS,$NEXT" >/dev/null
notify-send -a Hyprland -t 1200 "Scale" "$NAME → ${NEXT}x"
