#!/usr/bin/env python3
"""themer - a keyboard-driven TUI to theme the whole rice.

Background (image/gif), background music, a color editor with live truecolor
swatches, and saved theme profiles you can switch between.
"""
import curses, os, glob
import core

HOME = os.path.expanduser("~")

# color keys shown in the editor (label, key)
COLOR_KEYS = [
    ("accent",          "accent"),
    ("accent 2",        "accent2"),
    ("bright",          "bright"),
    ("dim",             "dim"),
    ("background",      "bg"),
    ("background alt",  "bg_alt"),
    ("text",            "text"),
    ("text dim",        "text_dim"),
    ("inactive border", "border_inactive"),
    ("red",             "red"),
    ("green",           "green"),
    ("yellow",          "yellow"),
    ("blue",            "blue"),
    ("aqua",            "aqua"),
    ("purple",          "purple"),
]

SWATCH_BASE = 40   # curses color/pair slots start here

# ---- color helpers ---------------------------------------------------------
def hex_ok(s):
    s = s.lstrip("#")
    return len(s) == 6 and all(ch in "0123456789abcdefABCDEF" for ch in s)


def hex_to_1000(h):
    h = h.lstrip("#")
    return [int(h[i:i+2], 16) * 1000 // 255 for i in (0, 2, 4)]


def set_swatch(slot, hexcolor):
    """Define a curses color+pair for a solid swatch; return pair id (or -1)."""
    if not curses.can_change_color() or not hex_ok(hexcolor):
        return -1
    try:
        r, g, b = hex_to_1000(hexcolor)
        curses.init_color(slot, r, g, b)
        curses.init_pair(slot, slot, slot)
        return slot
    except curses.error:
        return -1


# ---- small input field -----------------------------------------------------
def text_input(scr, y, x, initial, maxlen, on_change=None):
    """Inline editable field. Returns final string, or None if cancelled (esc)."""
    buf = list(initial)
    curses.curs_set(1)
    while True:
        scr.move(y, x)
        scr.clrtoeol()
        scr.addstr(y, x, "".join(buf))
        scr.move(y, x + len(buf))
        if on_change:
            on_change("".join(buf))
        scr.refresh()
        ch = scr.getch()
        if ch in (10, 13):
            curses.curs_set(0); return "".join(buf)
        if ch == 27:
            curses.curs_set(0); return None
        if ch in (curses.KEY_BACKSPACE, 127, 8):
            if buf: buf.pop()
        elif 32 <= ch < 127 and len(buf) < maxlen:
            buf.append(chr(ch))


# ---- screens ---------------------------------------------------------------
def draw_header(scr, title):
    scr.addstr(0, 2, "  THEMER ", curses.A_BOLD | curses.color_pair(1))
    scr.addstr(0, 14, title, curses.A_DIM)


def colors_screen(scr, theme):
    sel = 0
    c = theme["colors"]
    while True:
        scr.clear()
        draw_header(scr, "/ colors   (enter edit, a apply, esc back)")
        for i, (label, key) in enumerate(COLOR_KEYS):
            y = 2 + i
            attr = curses.A_REVERSE if i == sel else curses.A_NORMAL
            scr.addstr(y, 2, f"{label:>16}", attr)
            scr.addstr(y, 20, c[key])
            pair = set_swatch(SWATCH_BASE + i, c[key])
            if pair >= 0:
                scr.addstr(y, 30, "      ", curses.color_pair(pair))
        scr.addstr(2 + len(COLOR_KEYS) + 1, 2,
                   "↑/↓ move   enter edit   a apply to system   esc back", curses.A_DIM)
        scr.refresh()
        ch = scr.getch()
        if ch in (27, ord('q')):
            return
        elif ch == curses.KEY_UP:
            sel = (sel - 1) % len(COLOR_KEYS)
        elif ch == curses.KEY_DOWN:
            sel = (sel + 1) % len(COLOR_KEYS)
        elif ch in (10, 13):
            label, key = COLOR_KEYS[sel]
            y = 2 + sel
            def preview(s):
                p = set_swatch(SWATCH_BASE + sel, s)
                if p >= 0:
                    scr.addstr(y, 30, "      ", curses.color_pair(p))
            scr.addstr(y, 20, " " * 9)
            val = text_input(scr, y, 20, c[key].lstrip("#"), 6, preview)
            if val is not None and hex_ok(val):
                c[key] = "#" + val.lstrip("#")
        elif ch == ord('a'):
            scr.addstr(0, 60, "applying...", curses.A_BLINK); scr.refresh()
            core.apply_colors(theme)


def background_screen(scr, theme):
    cur = theme.get("wallpaper", "")
    start_dir = os.path.dirname(cur) if cur else os.path.join(HOME, "Pictures")
    if not os.path.isdir(start_dir):
        start_dir = HOME
    cwd = start_dir
    sel = 0
    exts = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4", ".webm")
    while True:
        entries = [".."] + sorted(
            [d for d in os.listdir(cwd) if os.path.isdir(os.path.join(cwd, d)) and not d.startswith(".")]) + \
            sorted([f for f in os.listdir(cwd)
                    if f.lower().endswith(exts)])
        sel = max(0, min(sel, len(entries) - 1))
        scr.clear()
        draw_header(scr, "/ background")
        scr.addstr(2, 2, cwd[:70], curses.A_DIM)
        scr.addstr(3, 2, f"current: {os.path.basename(cur) if cur else '(none)'}")
        top = max(0, sel - 15)
        for i, e in enumerate(entries[top:top+18]):
            idx = top + i
            full = os.path.join(cwd, e)
            tag = "/" if os.path.isdir(full) and e != ".." else ""
            attr = curses.A_REVERSE if idx == sel else curses.A_NORMAL
            scr.addstr(5 + i, 4, f"{e}{tag}"[:60], attr)
        scr.addstr(24, 2, "↑/↓ move  enter open/select  esc back", curses.A_DIM)
        scr.refresh()
        ch = scr.getch()
        if ch in (27, ord('q')):
            return
        elif ch == curses.KEY_UP:
            sel = (sel - 1) % len(entries)
        elif ch == curses.KEY_DOWN:
            sel = (sel + 1) % len(entries)
        elif ch in (10, 13):
            e = entries[sel]
            full = os.path.normpath(os.path.join(cwd, e))
            if e == "..":
                cwd = os.path.dirname(cwd); sel = 0
            elif os.path.isdir(full):
                cwd = full; sel = 0
            else:
                theme["wallpaper"] = full
                cur = full
                scr.addstr(0, 60, "setting...", curses.A_BLINK); scr.refresh()
                core.set_wallpaper(full)


def music_screen(scr, theme):
    m = theme.setdefault("music", {"enabled": False, "path": os.path.join(HOME, "Music"), "volume": 45})
    sel = 0
    rows = ["enabled", "volume", "folder/file"]
    while True:
        scr.clear()
        draw_header(scr, "/ music")
        scr.addstr(3, 4, f"{'enabled':>12} : {'ON ' if m['enabled'] else 'OFF'}",
                   curses.A_REVERSE if sel == 0 else 0)
        bar = "█" * (m["volume"] // 5) + "░" * (20 - m["volume"] // 5)
        scr.addstr(4, 4, f"{'volume':>12} : [{bar}] {m['volume']}%",
                   curses.A_REVERSE if sel == 1 else 0)
        scr.addstr(5, 4, f"{'path':>12} : {m['path'][-50:]}",
                   curses.A_REVERSE if sel == 2 else 0)
        scr.addstr(8, 2, "↑/↓ move   space/enter toggle   ←/→ volume   enter(path) edit   esc back",
                   curses.A_DIM)
        scr.refresh()
        ch = scr.getch()
        if ch in (27, ord('q')):
            return
        elif ch == curses.KEY_UP:
            sel = (sel - 1) % 3
        elif ch == curses.KEY_DOWN:
            sel = (sel + 1) % 3
        elif sel == 0 and ch in (10, 13, ord(' ')):
            m["enabled"] = not m["enabled"]; core.apply_music(m)
        elif sel == 1 and ch == curses.KEY_LEFT:
            m["volume"] = max(0, m["volume"] - 5); core.set_volume(m["volume"])
        elif sel == 1 and ch == curses.KEY_RIGHT:
            m["volume"] = min(100, m["volume"] + 5); core.set_volume(m["volume"])
        elif sel == 2 and ch in (10, 13):
            scr.addstr(10, 4, "path: ")
            val = text_input(scr, 10, 10, m["path"], 120)
            if val:
                m["path"] = os.path.expanduser(val.strip())
                if m["enabled"]:
                    core.apply_music({**m, "enabled": False}); core.apply_music(m)


def themes_screen(scr, theme, state):
    sel = 0
    while True:
        names = core.list_themes()
        scr.clear()
        draw_header(scr, "/ themes   (enter switch, s save, d delete)")
        cur = state.get("current")
        for i, n in enumerate(names):
            mark = "● " if n == cur else "  "
            attr = curses.A_REVERSE if i == sel else curses.A_NORMAL
            scr.addstr(3 + i, 4, f"{mark}{n}", attr)
        scr.addstr(3 + len(names) + 2, 2,
                   "enter switch   s save current as...   d delete   esc back", curses.A_DIM)
        scr.refresh()
        ch = scr.getch()
        if ch in (27, ord('q')):
            return
        elif ch == curses.KEY_UP and names:
            sel = (sel - 1) % len(names)
        elif ch == curses.KEY_DOWN and names:
            sel = (sel + 1) % len(names)
        elif ch in (10, 13) and names:
            name = names[sel]
            loaded = core.load_theme(name)
            theme.clear(); theme.update(loaded)
            state["current"] = name
            scr.addstr(0, 55, "switching...", curses.A_BLINK); scr.refresh()
            core.apply_all(theme)
        elif ch == ord('s'):
            scr.addstr(1, 2, "save as: ")
            name = text_input(scr, 1, 11, theme.get("name", "mytheme"), 40)
            if name:
                core.save_theme(name.strip(), theme)
        elif ch == ord('d') and names:
            core.delete_theme(names[sel]); sel = 0


def main(scr):
    curses.curs_set(0)
    curses.use_default_colors()
    curses.start_color()
    # accent for the header (orange-ish); fall back gracefully
    try:
        curses.init_color(30, 996, 502, 99); curses.init_pair(1, 30, -1)
    except curses.error:
        curses.init_pair(1, curses.COLOR_YELLOW, -1)

    cur = core.current_theme()
    names = core.list_themes()
    theme = core.load_theme(cur if cur in names else (names[0] if names else "gruvbox-orange"))
    state = {"current": theme["name"]}

    items = [
        ("Background  (image / gif)", lambda: background_screen(scr, theme)),
        ("Music",                     lambda: music_screen(scr, theme)),
        ("Colors",                    lambda: colors_screen(scr, theme)),
        ("Themes  (save / switch)",   lambda: themes_screen(scr, theme, state)),
        ("Apply now",                 lambda: core.apply_all(theme)),
    ]
    sel = 0
    while True:
        scr.clear()
        draw_header(scr, "")
        scr.addstr(2, 4, f"theme: {state.get('current','-')}", curses.color_pair(1) | curses.A_BOLD)
        for i, (label, _) in enumerate(items):
            attr = curses.A_REVERSE if i == sel else curses.A_NORMAL
            scr.addstr(5 + i, 4, f"  {label}  ", attr)
        scr.addstr(5 + len(items) + 2, 4, "↑/↓ move   enter select   q quit", curses.A_DIM)
        scr.refresh()
        ch = scr.getch()
        if ch in (ord('q'), 27):
            break
        elif ch == curses.KEY_UP:
            sel = (sel - 1) % len(items)
        elif ch == curses.KEY_DOWN:
            sel = (sel + 1) % len(items)
        elif ch in (10, 13):
            if items[sel][0] == "Apply now":
                scr.addstr(0, 55, "applying...", curses.A_BLINK); scr.refresh()
                core.apply_all(theme); state["current"] = theme["name"]
            else:
                items[sel][1]()


if __name__ == "__main__":
    curses.wrapper(main)
