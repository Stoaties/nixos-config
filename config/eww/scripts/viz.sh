#!/usr/bin/env bash
# Feeds an ASCII audio-spectrum line to eww (deflisten). Runs cava only while
# the dashboard is open (flag /tmp/dash_open); idles cheaply otherwise.
# cava is pinned to the *default sink's monitor* so it reacts to playback.
export PATH="$HOME/.nix-profile/bin:$PATH"
FLAG=/tmp/dash_open
CFG=/tmp/eww_cava.conf
FLAT="▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁▁"

MAP='
import sys
B = "▁▂▃▄▅▆▇█"
for line in sys.stdin:
    vals = [v for v in line.strip().rstrip(";").split(";") if v != ""]
    if vals:
        print("".join(B[min(7, max(0, int(float(v))))] for v in vals), flush=True)
'

gen_cfg() {
    local sink mon
    sink=$(pactl get-default-sink 2>/dev/null)
    mon="${sink:+${sink}.monitor}"
    cat > "$CFG" <<EOF
[general]
framerate = 30
bars = 36
autosens = 1
[input]
method = pulse
source = ${mon:-auto}
[output]
channels = mono
method = raw
raw_target = /dev/stdout
data_format = ascii
ascii_max_range = 7
EOF
}

while true; do
    if [ -f "$FLAG" ]; then
        gen_cfg
        ( cava -p "$CFG" 2>/dev/null | python3 -u -c "$MAP" ) &
        gpid=$!
        while [ -f "$FLAG" ]; do sleep 0.4; done
        pkill -P "$gpid" 2>/dev/null
        kill "$gpid" 2>/dev/null
        printf '%s\n' "$FLAT"
    else
        printf '%s\n' "$FLAT"
        sleep 1
    fi
done
