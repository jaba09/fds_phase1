#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1
d=results/phase9/$1
mkdir "$d"
exec >"$d/run.log" 2>&1
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,16p'
bash scripts/check.sh
test "$(df -Pk . | awk 'END{print $4}')" -gt 1048576
test "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -gt 1048576
export ROOM_PLUME_CSV="$d/column.csv"
time nice -n 19 results/phase9/room jet "${2:-}" > "$d/jet.csv"
echo completed
