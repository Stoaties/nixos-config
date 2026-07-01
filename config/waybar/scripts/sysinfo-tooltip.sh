#!/usr/bin/env bash
# Emits Waybar JSON: a static label + a rich tooltip with live system stats.
# Output is one line of JSON: {"text":"","tooltip":"..."}

TEMP_INPUT="/sys/devices/pci0000:00/0000:00:18.3/hwmon"

# ---- CPU usage (sample /proc/stat twice) ------------------------------------
read_cpu() { awk '/^cpu /{print $2+$3+$4+$6+$7+$8, $2+$3+$4+$5+$6+$7+$8}' /proc/stat; }
read a1 t1 < <(read_cpu); sleep 0.25; read a2 t2 < <(read_cpu)
cpu=$(awk -v a1="$a1" -v t1="$t1" -v a2="$a2" -v t2="$t2" \
    'BEGIN{d=t2-t1; printf (d>0)? "%.0f" : "0", (a2-a1)/d*100}')

# ---- load + cores -----------------------------------------------------------
read l1 l5 l15 _ < /proc/loadavg
cores=$(nproc)

# ---- memory + swap ----------------------------------------------------------
mem=$(free -b | awk '/^Mem:/{printf "%.1fG / %.1fG  (%.0f%%)", $3/1073741824, $2/1073741824, $3/$2*100}')
swap=$(free -b | awk '/^Swap:/{ if($2>0) printf "%.1fG / %.1fG  (%.0f%%)", $3/1073741824, $2/1073741824, $3/$2*100; else printf "none"}')

# ---- disk -------------------------------------------------------------------
disk=$(df -h --output=used,size,pcent /home | awk 'NR==2{printf "%s / %s  (%s)", $1, $2, $3}')

# ---- cpu temp (k10temp) -----------------------------------------------------
traw=$(cat "$TEMP_INPUT"/hwmon*/temp1_input 2>/dev/null | head -1)
temp=$([ -n "$traw" ] && awk -v t="$traw" 'BEGIN{printf "%.0f°C", t/1000}' || echo "n/a")

# ---- uptime -----------------------------------------------------------------
up=$(awk '{s=int($1); d=int(s/86400); h=int((s%86400)/3600); m=int((s%3600)/60);
          out=""; if(d>0) out=out d"d "; if(h>0) out=out h"h "; out=out m"m";
          print out}' /proc/uptime)

# ---- top 5 processes by CPU -------------------------------------------------
top=$(ps -eo pcpu,comm --sort=-pcpu --no-headers 2>/dev/null \
      | awk '$2!="ps"{printf "  %5.1f%%  %s\\n", $1, $2; if(++n==5) exit}')

tooltip=$(cat <<EOF
<b>  System</b>
  CPU      ${cpu}%   (${cores} cores)
  Load     ${l1}  ${l5}  ${l15}
  Temp     ${temp}
  Memory   ${mem}
  Swap     ${swap}
  Storage  ${disk}
  Uptime   ${up}

<b>  Top processes</b>
${top}
EOF
)

# Collapse real newlines into \n for JSON, keep already-escaped \n from awk
tooltip=${tooltip//$'\n'/\\n}
printf '{"text":"","tooltip":"%s"}\n' "$tooltip"
