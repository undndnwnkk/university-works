#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
OUT=results/passport.txt

{
    echo "=== date";     date
    echo "=== uname";    uname -a
    echo "=== lscpu";    lscpu
    echo "=== lscpu -e"; lscpu -e
    echo "=== nproc";    nproc
    echo "=== free";     free -h
    echo "=== disks";    lsblk -o NAME,ROTA,MODEL,SIZE,MOUNTPOINTS
    echo "=== fs";       df -T data/
    echo "=== nocow";    lsattr data/
    echo "=== governor"; cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
} > "$OUT"

echo "saved to $OUT"
