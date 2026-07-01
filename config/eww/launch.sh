#!/usr/bin/env bash
# Toggle the custom eww system-monitor pane.
export PATH="$HOME/.nix-profile/bin:$PATH"

# Ensure the eww daemon is up and actually ready before talking to it
if ! eww ping >/dev/null 2>&1; then
    eww daemon >/dev/null 2>&1
    for _ in $(seq 1 50); do
        eww ping >/dev/null 2>&1 && break
        sleep 0.1
    done
fi

eww open --toggle sysmon
