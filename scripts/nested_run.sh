#!/bin/bash
set -eo pipefail
d=results/phase8/pilot
set -C
exec >"$d/run.log" 2>&1
source "$HOME/FDS/FDS-6.11.2_SMV-6.11.3/bin/FDS6VARS.sh"
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
tmux ls
ps -eo pid,comm,ni,%cpu --sort=-%cpu | head -15 || true
bash scripts/check.sh
test "$(df -Pk . | awk 'END{print $4}')" -gt 1048576
test "$(awk '/MemAvailable/{print $2}' /proc/meminfo)" -gt 1048576
nice -n 19 python3 -B scripts/run_case.py "$d" --threads 1 --timeout 600
python3 -B scripts/analyze.py "$d" > "$d/audit.json"
python3 -B scripts/nested_energy.py audit "$d"
echo completed
