#!/usr/bin/env python3
"""Google Calendar for the eww dashboard.

Usage: gcal.py [list | add <text...>]
  list  -> JSON of upcoming events
  add   -> quickAdd natural-language event ("Lunch with Sam tomorrow 1pm")
"""
import datetime as dt
import json, os, sys, time, urllib.parse, urllib.request

CONF = os.path.expanduser("~/.config/eww")
TOKEN = os.path.join(CONF, "gcal_token.json")

env = {}
try:
    for line in open(os.path.join(CONF, "gcal.env")):
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.strip().split("=", 1)
            env[k] = v
except OSError:
    pass
CID, CSEC = env.get("GCAL_CLIENT_ID", ""), env.get("GCAL_CLIENT_SECRET", "")


def out(ok, events=None, err=""):
    print(json.dumps({"ok": ok, "events": events or [], "err": err}))


def access_token():
    """Return a valid access token, refreshing + caching as needed."""
    with open(TOKEN) as f:
        tok = json.load(f)
    if tok.get("access_token") and tok.get("expires_at", 0) > time.time() + 60:
        return tok["access_token"]
    data = urllib.parse.urlencode({
        "client_id": CID, "client_secret": CSEC,
        "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"}).encode()
    new = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data=data))
    tok["access_token"] = new["access_token"]
    tok["expires_at"] = time.time() + new.get("expires_in", 3600)
    json.dump(tok, open(TOKEN, "w"))
    return tok["access_token"]


def api(path, method="GET", data=None, query=None):
    url = "https://www.googleapis.com/calendar/v3" + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": "Bearer " + access_token(),
        "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=10))


def fmt(ev):
    s = ev.get("start", {})
    if "dateTime" in s:
        d = dt.datetime.fromisoformat(s["dateTime"])
        when = d.strftime("%d/%m %H:%M")
    else:  # all-day
        d = dt.date.fromisoformat(s["date"])
        when = d.strftime("%d/%m") + " all-day"
    return {"when": when, "summary": (ev.get("summary") or "(no title)")[:26]}


if not os.path.exists(TOKEN):
    out(False, err="not authorized")
    sys.exit(0)

cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
try:
    if cmd == "add" and len(sys.argv) > 2:
        api("/calendars/primary/events/quickAdd", "POST",
            query={"text": " ".join(sys.argv[2:])})
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    res = api("/calendars/primary/events", query={
        "timeMin": now, "maxResults": 8, "singleEvents": "true",
        "orderBy": "startTime"})
    out(True, [fmt(e) for e in res.get("items", [])])
except Exception as e:
    out(False, err=str(e)[:60])
