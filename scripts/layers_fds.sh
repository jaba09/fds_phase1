#!/bin/bash
set -eo pipefail
d=results/phase4/"$1"
python3 -B scripts/layers_fds.py "$d" "${@:2}"
exec >"$d/run.log" 2>&1
source "$HOME/FDS/FDS-6.11.2_SMV-6.11.3/bin/FDS6VARS.sh"
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | sed -n '1,12p'
bash scripts/check.sh
nice -n 19 python3 scripts/run_case.py "$d" --threads 1 --timeout 3600
python3 -B scripts/analyze.py "$d" > "$d/audit.json"
python3 -B scripts/door_budget.py "$d" > "$d/budget.json"
python3 -B scripts/door_boxes.py "$d" > "$d/balances.log"
echo completed
