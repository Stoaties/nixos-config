#!/usr/bin/env python3
"""File-backed todo list for the eww dashboard.

Usage: todo.py [list | add <text...> | toggle <i> | remove <i> | clear-done]
Always prints the current list as JSON.
"""
import json, os, sys

F = os.path.expanduser("~/.config/eww/todo.json")


def load():
    try:
        with open(F) as fh:
            d = json.load(fh)
            return d if isinstance(d, list) else []
    except Exception:
        return []


def save(d):
    try:
        with open(F, "w") as fh:
            json.dump(d, fh)
    except OSError:
        pass


args = sys.argv[1:]
cmd = args[0] if args else "list"
d = load()

if cmd == "add" and len(args) > 1:
    text = " ".join(args[1:]).strip()
    if text:
        d.append({"text": text, "done": False})
    save(d)
elif cmd == "toggle" and len(args) > 1:
    i = int(args[1])
    if 0 <= i < len(d):
        d[i]["done"] = not d[i].get("done", False)
    save(d)
elif cmd == "remove" and len(args) > 1:
    i = int(args[1])
    if 0 <= i < len(d):
        d.pop(i)
    save(d)
elif cmd == "clear-done":
    d = [t for t in d if not t.get("done")]
    save(d)

items = [{"i": i, "text": t.get("text", ""), "done": bool(t.get("done"))}
         for i, t in enumerate(d)]
print(json.dumps({"count": len(items), "left": sum(1 for t in d if not t.get("done")),
                  "items": items}))
