#!/bin/bash
set -euo pipefail
test -n "$TMUX"
d=results/phase2/"${1:?new result name}"
mkdir "$d"
exec >"$d/run.log" 2>&1
export OMP_NUM_THREADS=1
cp scripts/{room.cpp,pressure.hpp,transport.hpp,room_grid.hpp} "$d/"
nice -n 19 g++ -O3 -std=c++17 -Wall -Wextra "$d/room.cpp" -o "$d/room"
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,12p'
bash scripts/check.sh
/usr/bin/time -v nice -n 19 "$d/room" room "${@:2}" > "$d/room.csv"
echo completed
nice -n 19 python3 -B scripts/phase2.py "$d" > "$d/analysis.log" 2>&1
