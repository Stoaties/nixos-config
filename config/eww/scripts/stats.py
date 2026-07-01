#!/usr/bin/env python3
"""Emit system stats (with pre-rendered ASCII bars) for the eww sysmon pane."""
import glob, json, os, shutil, socket, subprocess, time

STATE = "/tmp/eww_sysmon_net.json"
TEMP_GLOB = "/sys/devices/pci0000:00/0000:00:18.3/hwmon/hwmon*/temp1_input"
SPARK = "▁▂▃▄▅▆▇█"


def bar(pct, width=10):
    pct = max(0.0, min(100.0, pct))
    filled = round(pct / 100 * width)
    return "█" * filled + "░" * (width - filled)


# ---- CPU: sample /proc/stat twice -------------------------------------------
def read_stat():
    cpus = {}
    for line in open("/proc/stat"):
        if line.startswith("cpu"):
            parts = line.split()
            if parts[0] == "cpu" or parts[0][3:].isdigit():
                vals = list(map(int, parts[1:]))
                idle = vals[3] + vals[4]
                cpus[parts[0]] = (sum(vals), idle)
    return cpus


a = read_stat(); time.sleep(0.3); b = read_stat()
usage = {}
for k in a:
    dt = b[k][0] - a[k][0]
    di = b[k][1] - a[k][1]
    usage[k] = (1 - di / dt) * 100 if dt > 0 else 0.0
cpu_avg = usage.get("cpu", 0.0)
cores = sorted((k for k in usage if k != "cpu"), key=lambda x: int(x[3:]))
spark = "".join(SPARK[min(7, int(usage[c] / 100 * 8))] for c in cores)

# ---- memory -----------------------------------------------------------------
mi = {}
for line in open("/proc/meminfo"):
    k, v = line.split(":")
    mi[k] = int(v.split()[0]) * 1024  # kB -> bytes
mem_total = mi["MemTotal"]
mem_used = mem_total - mi["MemAvailable"]
mem_pct = mem_used / mem_total * 100
GB = 1024 ** 3


# ---- network ----------------------------------------------------------------
def default_iface():
    try:
        for line in subprocess.check_output(["ip", "route"], text=True).splitlines():
            if line.startswith("default"):
                return line.split()[4]
    except Exception:
        pass
    for n in sorted(os.listdir("/sys/class/net")):
        if n == "lo" or n.startswith(("br-", "docker", "veth", "tailscale")):
            continue
        try:
            if open(f"/sys/class/net/{n}/operstate").read().strip() == "up":
                return n
        except OSError:
            continue
    return "lo"


def human(bps):
    for u in ("B", "K", "M", "G"):
        if bps < 1024 or u == "G":
            return f"{bps:.0f}{u}" if u == "B" else f"{bps:.1f}{u}"
        bps /= 1024


def rxtx(name):
    try:
        return (int(open(f"/sys/class/net/{name}/statistics/rx_bytes").read()),
                int(open(f"/sys/class/net/{name}/statistics/tx_bytes").read()))
    except OSError:
        return 0, 0


iface = default_iface()
rx, tx = rxtx(iface)
now = time.time()
up = down = 0.0
fresh = False
try:
    p = json.load(open(STATE)); dt = now - p["t"]
    # only trust the saved sample if it's recent (the daemon pauses polling
    # while the pane is closed, so a stale gap would average away the rate)
    if p.get("iface") == iface and 0 < dt <= 4:
        down = max(0.0, (rx - p["rx"]) / dt)
        up = max(0.0, (tx - p["tx"]) / dt)
        fresh = True
except Exception:
    pass
if not fresh:
    # stale / first run / iface changed: take a short live sample for the
    # true current speed instead of an average since the pane was last open
    time.sleep(0.6)
    rx2, tx2 = rxtx(iface)
    down = max(0.0, (rx2 - rx) / 0.6)
    up = max(0.0, (tx2 - tx) / 0.6)
    rx, tx, now = rx2, tx2, time.time()
try:
    json.dump({"t": now, "rx": rx, "tx": tx, "iface": iface}, open(STATE, "w"))
except OSError:
    pass


# ---- temp / disk / uptime / procs -------------------------------------------
def cpu_temp():
    for p in sorted(glob.glob(TEMP_GLOB)):
        try:
            return round(int(open(p).read()) / 1000)
        except OSError:
            continue
    return 0


s = int(float(open("/proc/uptime").read().split()[0]))
upt = (f"{s//86400}d " if s >= 86400 else "") + f"{(s%86400)//3600}h {(s%3600)//60}m"
du = shutil.disk_usage("/home")

procs = []
try:
    out = subprocess.check_output(
        ["ps", "-eo", "pcpu,comm", "--sort=-pcpu", "--no-headers"], text=True)
    for line in out.splitlines():
        c, _, name = line.strip().partition(" ")
        name = name.strip()
        if name in ("ps", "python3", "python3.14"):
            continue
        procs.append({"name": name[:11].ljust(11), "cpu": f"{float(c):>4.1f}", "bar": bar(float(c), 6)})
        if len(procs) == 4:
            break
except Exception:
    pass

print(json.dumps({
    "host": socket.gethostname(),
    "uptime": upt,
    "temp": cpu_temp(),
    "cpu": round(cpu_avg),
    "cpu_bar": bar(cpu_avg),
    "cores": spark,
    "ram": round(mem_pct),
    "ram_bar": bar(mem_pct),
    "ram_txt": f"{mem_used/GB:.1f}/{mem_total/GB:.0f}G",
    "disk": round(du.used / du.total * 100),
    "disk_bar": bar(du.used / du.total * 100),
    "disk_txt": f"{du.used/GB:.0f}/{du.total/GB:.0f}G",
    "net_up": up if isinstance(up, str) else human(up),
    "net_down": down if isinstance(down, str) else human(down),
    "procs": procs,
}))
