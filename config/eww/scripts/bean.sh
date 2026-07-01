#!/usr/bin/env bash
# Persistent bean counter (0-100), stored in a file so it survives reboots.
# Usage: bean.sh [get | inc | dec]   -> always prints the current value
F="$HOME/.config/eww/bean_count"

[ -f "$F" ] || echo 0 > "$F"
v=$(cat "$F" 2>/dev/null)
[[ "$v" =~ ^-?[0-9]+$ ]] || v=0

case "$1" in
    inc) v=$((v + 1)); ((v > 100)) && v=100; echo "$v" > "$F" ;;
    dec) v=$((v - 1)); ((v < 0))   && v=0;   echo "$v" > "$F" ;;
esac

echo "$v"
