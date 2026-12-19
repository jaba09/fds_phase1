#!/bin/bash
set -euo pipefail
test -n "$TMUX"
d=results/phase6/"${1:?new attempt}"
mkdir "$d"
exec >"$d/run.log" 2>&1
export OMP_NUM_THREADS=1 ROOM_LAYER_CSV="$d/layers.csv"
export ROOM_CIRCULATION_CSV="$d/circulation.csv"
cp scripts/{room.cpp,room_grid.hpp,transport.hpp,pressure.hpp} "$d/"
nice -n 19 g++ -Wall -Wextra -O3 -std=c++17 "$d/room.cpp" -o "$d/room"
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,12p'
bash scripts/check.sh
/usr/bin/time -v nice -n 19 "$d/room" room "${@:2}" > "$d/room.csv"
if [[ "$1" == control ]]; then cmp "$d/room.csv" results/phase4/baseline/room.csv; fi
echo completed
nice -n 19 python3 -B scripts/phase2.py "$d" > "$d/analysis.log" 2>&1
