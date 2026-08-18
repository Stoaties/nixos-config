#!/usr/bin/env python3
"""hyprland keybinds — TUI cheatsheet parsed from ~/.config/hypr/hyprland.conf.

Same look and feel as themer: gruvbox-driven from the active theme, keyboard
driven, scrollable, with `/` search. Read-only viewer.
"""
import curses, os, re, json

HOME = os.path.expanduser("~")
CONF = os.path.join(HOME, ".config/hypr/hyprland.conf")
STATE = os.path.join(HOME, ".config/themer/state.json")
THEMES_DIR = os.path.join(HOME, ".config/themer/themes")

FALLBACK = {
    "bg": "#1d2021", "accent": "#fe8019", "accent2": "#fabd2f",
    "text": "#ebdbb2", "text_dim": "#a89984",
}


def load_colors():
    try:
        name = json.load(open(STATE))["current"]
        t = json.load(open(os.path.join(THEMES_DIR, name + ".json")))
        c = dict(FALLBACK); c.update(t.get("colors", {}))
        return c
    except Exception:
        return dict(FALLBACK)


# ---- parse ----------------------------------------------------------------
BIND_RE = re.compile(r"^\s*(bind[a-z]*)\s*=\s*(.*)$")
VAR_RE  = re.compile(r"^\s*\$(\w+)\s*=\s*(.*?)(?:\s+#.*)?$")
CFG_KW  = re.compile(r"^(bind[a-z]*|windowrule|exec-once|monitor|input|general|decoration)\b")


def parse(path):
    variables = {}
    sections = []  # [(title, [entries])]
    cur_title = "General"
    cur_entries = []
    pending = None

    def flush():
        if cur_entries:
            sections.append((cur_title, list(cur_entries)))

    with open(path) as f:
        for raw in f:
            line = raw.rstrip("\n")
            s = line.strip()
            if not s:
                pending = None
                continue
            if s.startswith("#"):
                text = s.lstrip("#").strip()
                # ignore commented-out config lines, URLs, and long-form notes
                if not text or CFG_KW.match(text):
                    continue
                if "http" in text.lower() or len(text) > 55:
                    continue
                pending = text
                continue
            m = VAR_RE.match(line)
            if m:
                variables[m.group(1)] = m.group(2).strip().strip('"')
                continue
            m = BIND_RE.match(line)
            if not m:
                pending = None
                continue
            if pending:
                flush()
                cur_title = pending
                cur_entries = []
                pending = None
            rest = m.group(2)
            parts = [p.strip() for p in rest.split(",", 3)]
            while len(parts) < 4:
                parts.append("")
            mods, key, action, arg = parts
            cur_entries.append({"mods": mods, "key": key,
                                "action": action, "arg": arg})
    flush()

    def sub(v):
        for name, val in variables.items():
            v = v.replace(f"${name}", val)
        return v
    for _, entries in sections:
        for e in entries:
            for k in ("mods", "key", "action", "arg"):
                e[k] = sub(e[k])
    return sections


KEY_ALIASES = {
    "MINUS": "-", "PERIOD": ".", "SPACE": "Space", "TAB": "Tab",
    "left": "←", "right": "→", "up": "↑", "down": "↓",
    "mouse_up": "ScrollUp", "mouse_down": "ScrollDown",
    "mouse:272": "LMB", "mouse:273": "RMB",
}


def shortcut(e):
    mods = e["mods"].replace(" ", "+") if e["mods"] else ""
    key = KEY_ALIASES.get(e["key"], e["key"])
    return f"{mods}+{key}" if mods and key else (mods or key)


def action(e):
    if e["action"] == "exec":
        return e["arg"]
    return f"{e['action']} {e['arg']}".strip()


# ---- ui -------------------------------------------------------------------
def hex_to_1000(h):
    h = h.lstrip("#")
    return [int(h[i:i+2], 16) * 1000 // 255 for i in (0, 2, 4)]


def set_color(slot, hexcolor):
    try:
        r, g, b = hex_to_1000(hexcolor)
        curses.init_color(slot, r, g, b)
    except (curses.error, ValueError):
        pass


def build_rows(sections, query):
    q = query.lower().strip()
    out = []
    for title, entries in sections:
        keep = []
        for e in entries:
            sc, ac = shortcut(e), action(e)
            if not q or q in sc.lower() or q in ac.lower() or q in title.lower():
                keep.append((sc, ac))
        if keep:
            out.append(("h", title))
            for sc, ac in keep:
                out.append(("r", sc, ac))
    return out


def draw(scr, sections, query, scroll, search_mode):
    scr.erase()
    h, w = scr.getmaxyx()
    rows = build_rows(sections, query)

    title = "  hyprland keybinds  "
    try:
        scr.addstr(0, 0, title.ljust(w), curses.color_pair(3) | curses.A_BOLD)
    except curses.error:
        pass

    content_h = h - 3
    max_scroll = max(0, len(rows) - content_h)
    scroll = max(0, min(scroll, max_scroll))

    sc_col = 2
    ac_col = min(max(24, w // 3), w - 10)
    y = 2
    for i in range(scroll, min(scroll + content_h, len(rows))):
        r = rows[i]
        try:
            if r[0] == "h":
                scr.addstr(y, 2, r[1][:w - 4],
                           curses.color_pair(2) | curses.A_BOLD)
            else:
                _, sc, ac = r
                scr.addstr(y, sc_col, sc[:ac_col - sc_col - 1],
                           curses.color_pair(2))
                scr.addstr(y, ac_col, ac[:w - ac_col - 1],
                           curses.color_pair(1))
        except curses.error:
            pass
        y += 1

    if search_mode or query:
        prompt = f" / {query}" + ("_" if search_mode else "")
        try:
            scr.addstr(h - 2, 0, prompt.ljust(w), curses.color_pair(4))
        except curses.error:
            pass
    hint = " j/k ↓/↑ scroll · PgUp/PgDn · g/G top/bot · / search · q quit "
    try:
        scr.addstr(h - 1, 0, hint.ljust(w), curses.color_pair(4))
    except curses.error:
        pass
    scr.refresh()
    return scroll, content_h


def main(scr):
    curses.curs_set(0)
    curses.use_default_colors()
    if curses.can_change_color():
        c = load_colors()
        set_color(20, c["bg"])
        set_color(21, c["text"])
        set_color(22, c["text_dim"])
        set_color(23, c["accent"])
        set_color(24, c["accent2"])
        try:
            curses.init_pair(1, 21, 20)
            curses.init_pair(2, 23, 20)
            curses.init_pair(3, 24, 20)
            curses.init_pair(4, 22, 20)
            scr.bkgd(" ", curses.color_pair(1))
        except curses.error:
            pass

    try:
        sections = parse(CONF)
    except FileNotFoundError:
        sections = [("error", [])]

    query = ""
    scroll = 0
    search_mode = False

    while True:
        scroll, content_h = draw(scr, sections, query, scroll, search_mode)
        ch = scr.getch()

        if search_mode:
            if ch in (10, 13):
                search_mode = False
            elif ch == 27:
                search_mode = False; query = ""
            elif ch in (curses.KEY_BACKSPACE, 127, 8):
                query = query[:-1]
            elif 32 <= ch < 127:
                query += chr(ch)
            continue

        if ch in (ord("q"), 27):
            return
        if ch == ord("/"):
            search_mode = True; query = ""
        elif ch in (ord("j"), curses.KEY_DOWN):
            scroll += 1
        elif ch in (ord("k"), curses.KEY_UP):
            scroll -= 1
        elif ch in (curses.KEY_NPAGE, ord(" ")):
            scroll += max(1, content_h - 2)
        elif ch == curses.KEY_PPAGE:
            scroll -= max(1, content_h - 2)
        elif ch in (curses.KEY_HOME, ord("g")):
            scroll = 0
        elif ch in (curses.KEY_END, ord("G")):
            scroll = 10 ** 9


if __name__ == "__main__":
    curses.wrapper(main)
