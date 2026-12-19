#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1
case "$1" in zero|paired|pulse) ;; *) exit 2 ;; esac
d=results/phase11/$1
mkdir "$d"
exec >"$d/run.log" 2>&1
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,16p'
bash scripts/check.sh
test "$(df -Pk . | awk 'END{print $4}')" -gt 1048576
test "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -gt 1048576
(cd "$d" && time nice -n 19 ../room pilot "$1" > room.csv)
echo completed
