#!/bin/bash
set -eu
dest=${1:?new output directory required}
mkdir "$dest"
exec >"$dest/log" 2>&1
export OMP_NUM_THREADS=1
g++ -O3 -std=c++17 -Wall -Wextra scripts/room.cpp -o "$dest/room"
for mode in rest pocket plume jet; do
    bash scripts/check.sh
    time nice -n 19 "$dest/room" "$mode" > "$dest/$mode.csv"
done
python3 scripts/analyze.py --diagnostic examples/smoke_test "$dest/jet.csv" > "$dest/comparison.json" || { test "$?" = 2 && echo "Diagnostic only: smoke energy gate failed" || exit 1; }
bash scripts/check.sh
time nice -n 19 "$dest/room" jet half > "$dest/half.csv"
python3 scripts/analyze.py --diagnostic examples/smoke_test "$dest/half.csv" > "$dest/half.json" || { test "$?" = 2 && echo "Diagnostic only: smoke energy gate failed" || exit 1; }
