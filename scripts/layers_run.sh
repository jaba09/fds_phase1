#!/bin/bash
set -euo pipefail
test -n "$TMUX"
d=results/phase4/"${1:?new attempt}"
mkdir "$d"
exec >"$d/run.log" 2>&1
export OMP_NUM_THREADS=1 ROOM_LAYER_CSV="$d/layers.csv"
cp scripts/{room.cpp,room_grid.hpp,transport.hpp,pressure.hpp} "$d/"
nice -n 19 g++ -Wall -Wextra -O3 -std=c++17 "$d/room.cpp" -o "$d/room"
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,12p'
bash scripts/check.sh
/usr/bin/time -v nice -n 19 "$d/room" room > "$d/room.csv"
cmp "$d/room.csv" results/phase2/probe/room.csv
echo completed
