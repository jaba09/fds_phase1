#!/bin/bash
set -euo pipefail
d=${1:?new result directory}
mkdir "$d"
exec > "$d/log" 2>&1
export OMP_NUM_THREADS=1
nice -n 19 g++ -std=c++17 -Wall -Wextra -O3 tests/momentum.cpp -o "$d/momentum"
bash scripts/check.sh
time nice -n 19 "$d/momentum" > "$d/errors.csv"
nice -n 19 g++ -std=c++17 -Wall -Wextra -O3 scripts/room.cpp -o "$d/room"
bash scripts/check.sh
time nice -n 19 "$d/room" jet > "$d/jet.csv"
cmp "$d/jet.csv" results/v3/jet.csv
echo "Jet history matches v3"
