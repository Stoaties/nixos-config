#!/usr/bin/env python3
"""Home Assistant light control for the eww dashboard.

Usage: ha.py [list | toggle <entity> | allon | alloff]
Always prints the current light states as JSON.
"""
import json, os, sys, urllib.request

ENV = os.path.expanduser("~/.config/eww/ha.env")
env = {}
try:
    for line in open(ENV):
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k] = v
except OSError:
    pass
URL = env.get("HA_URL", "")
TOKEN = env.get("HA_TOKEN", "")

# entities to expose, with short display names (add more tuples here later)
LIGHTS = [
    ("light.lumiere", "Lumiere"),
]
IDS = [e for e, _ in LIGHTS]


def req(path, data=None, method="GET"):
    r = urllib.request.Request(
        URL + path, method=method,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
    body = json.dumps(data).encode() if data is not None else None
    return urllib.request.urlopen(r, data=body, timeout=8)


cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
try:
    if cmd == "toggle" and len(sys.argv) > 2:
        req("/api/services/light/toggle", {"entity_id": sys.argv[2]}, "POST").read()
    elif cmd == "allon":
        req("/api/services/light/turn_on", {"entity_id": IDS}, "POST").read()
    elif cmd == "alloff":
        req("/api/services/light/turn_off", {"entity_id": IDS}, "POST").read()
    elif cmd == "bright" and len(sys.argv) > 3:
        entity = sys.argv[2]
        pct = max(0, min(100, int(float(sys.argv[3]))))
        # Only act when the user is actually interacting with the slider (the
        # eww eventbox creates this flag on hover). This blocks the spurious
        # onchange events eww's scale fires on construction / poll updates,
        # which would otherwise change the light by themselves. pct<1 is also a
        # no-op (use the on/off button to turn off).
        if pct >= 1 and os.path.exists("/tmp/lum_hovering"):
            req("/api/services/light/turn_on",
                {"entity_id": entity, "brightness_pct": pct}, "POST").read()
except Exception:
    pass

smap = {}
try:
    for s in json.load(req("/api/states")):
        smap[s["entity_id"]] = s
except Exception:
    pass

items = []
for eid, name in LIGHTS:
    s = smap.get(eid, {})
    a = s.get("attributes", {})
    br = a.get("brightness")
    items.append({
        "id": eid, "name": name,
        "on": s.get("state") == "on",
        "pct": round(br / 255 * 100) if br else 0,
    })
first = items[0] if items else {"on": False, "pct": 0}
print(json.dumps({"items": items, "anyon": any(i["on"] for i in items),
                  "ok": bool(smap),
                  "lumiere_on": first["on"], "lumiere_pct": first["pct"]}))
