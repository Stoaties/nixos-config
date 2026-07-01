#!/usr/bin/env python3
"""Parse `dunstctl history` into a compact JSON list for the eww dashboard."""
import json, subprocess


def field(n, key, default=""):
    v = n.get(key)
    if isinstance(v, dict):          # dunst wraps values as {"type":..,"data":..}
        return v.get("data", default)
    return default if v is None else v


try:
    out = subprocess.check_output(["dunstctl", "history"], text=True)
    blocks = json.loads(out).get("data", [])
    notifs = blocks[0] if blocks else []
except Exception:
    notifs = []

items = []
for n in notifs[:25]:
    app = str(field(n, "appname") or "system").strip()
    summary = str(field(n, "summary")).strip()
    body = " ".join(str(field(n, "body")).split())
    if not summary and not body:
        continue
    items.append({
        "app": app[:18],
        "summary": summary[:60] or app[:60],
        "body": body[:140],
    })

print(json.dumps({"count": len(items), "list": items}))
