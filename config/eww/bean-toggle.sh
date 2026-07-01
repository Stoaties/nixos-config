#!/usr/bin/env bash
# Toggle the standalone bean tracker window (Super+B). Mirrors launch.sh: make
# sure the eww daemon is up and ready before talking to it.
export PATH="$HOME/.nix-profile/bin:$PATH"

if ! eww ping >/dev/null 2>&1; then
    eww daemon >/dev/null 2>&1
    for _ in $(seq 1 50); do
        eww ping >/dev/null 2>&1 && break
        sleep 0.1
    done
fi

eww open --toggle bean
