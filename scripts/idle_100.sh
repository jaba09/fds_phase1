#!/bin/bash
# Run from project root in a dedicated tmux session.
set -eo pipefail
if [[ ${1:-} != scoped ]]; then
    test -n "$TMUX"
    exec systemd-run --user --scope --unit=iso100-idle -p CPUQuota=20% -p CPUWeight=idle chrt --idle 0 ionice -c 3 bash "$0" scoped
fi
source "$HOME/FDS/FDS-6.11.2_SMV-6.11.3/bin/FDS6VARS.sh"
export OMP_NUM_THREADS=1 OMP_THREAD_LIMIT=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 - <<'PY'
import os,pathlib
cg=pathlib.Path('/sys/fs/cgroup'+open('/proc/self/cgroup').readline().strip().split(':',2)[2])
quota,period=(cg/'cpu.max').read_text().split()
print(cg,quota,period,os.sched_getscheduler(0))
if os.sched_getscheduler(0)!=os.SCHED_IDLE or int(quota)*5!=int(period):
    raise SystemExit('Scheduling gate failed')
PY
sha256sum --quiet -c results/reference.sha256
name=iso_heat_100kw_100mm_door
dest=runs/idle02/$name
sha256sum --quiet -c runs/idle02/prepared.sha256
test ! -e "$dest/run_status.json" && test ! -e "$dest/fds_console.log" || exit 1
bash scripts/check.sh | tee "$dest/resources.log"
python3 scripts/run_case.py "$dest" --threads 1 --timeout 43200
python3 scripts/summarize.py "$dest"
python3 scripts/analyze.py "$dest" | tee "$dest/audit.json"
