#!/usr/bin/env bash
# Streams the current MPRIS player state as JSON lines for eww deflisten.
export PATH="$HOME/.nix-profile/bin:$PATH"

# Follow status/metadata changes. Python splits on the @@@ delimiter and
# JSON-encodes, so titles with quotes/specials can't break the JSON.
playerctl -p feishin,%any -F metadata \
    --format '{{status}}@@@{{artist}}@@@{{title}}@@@{{album}}' 2>/dev/null |
python3 -u -c '
import json, sys
print(json.dumps({"status":"Stopped","artist":"","title":"Nothing playing","album":""}), flush=True)
for line in sys.stdin:
    p = (line.rstrip("\n").split("@@@") + ["","","",""])[:4]
    st = p[0] or "Stopped"
    print(json.dumps({"status":st,"artist":p[1],"title":p[2] or "Nothing playing","album":p[3]}), flush=True)
'
