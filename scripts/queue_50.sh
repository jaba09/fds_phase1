#!/bin/bash
# One explicitly requested successor to the 100 mm run.
set -euo pipefail
test -n "$TMUX"
root=runs/idle03
prior=runs/idle02/iso_heat_100kw_100mm_door
exec 8>"$root/queue.lock"
flock -n 8 || exit 1
state(){
    echo "$(date -Is) $*" | tee "$root/state.tmp"
    mv "$root/state.tmp" "$root/state"
}
trap 'state "STOPPED at line $LINENO, inspect queue.log"; exit 1' ERR
state 'WAITING for iso100-idle to finish and pass audit'
while tmux has-session -t '=iso100-idle' 2>/dev/null; do sleep 60; done
state 'CHECKING predecessor and resource gates'
sha256sum --quiet -c results/reference.sha256
sha256sum --quiet -c runs/idle02/prepared.sha256
sha256sum --quiet -c "$root/prepared.sha256"
nice -n 19 python3 -B scripts/analyze.py "$prior" > "$root/predecessor.json"
python3 -B - <<'PY'
import json,sys
from pathlib import Path
sys.path.insert(0,'scripts')
from generate_cases import make_case
for folder,dx in [('idle02',.1),('idle03',.05)]:
    name,deck,_=make_case(dx,100,120)
    case=Path('runs')/folder/name
    if (case/(name+'.fds')).read_text()!=deck.replace('&DUMP DT_DEVC','&DUMP DT_HRR=0.001, DT_DEVC'):
        raise SystemExit('Geometry or case mismatch')
    if dx==.1:
        a=json.loads((case/'audit.json').read_text())
        if not a['passed'] or a!=json.loads(Path('runs/idle03/predecessor.json').read_text()):
            raise SystemExit('Predecessor audit failed or changed')
        print('10 cm wall seconds',a['wall_s'],'16x scaling estimate hours',16*a['wall_s']/3600)
        if abs(a['residual_fraction_of_source'])>.01:
            raise SystemExit('Review domain residual above 1% of input')
PY
while true; do
    tmux ls
    ps -eo pid,comm,ni,cls,%cpu --sort=-%cpu | sed -n '1,14p'
    bash scripts/check.sh
    if ! pgrep -x fds >/dev/null && awk '/MemAvailable:/{exit ($2<8388608)}' /proc/meminfo &&
       df -Pk . | awk 'NR==2{exit ($4<5242880)}'; then break; fi
    state 'WAITING for no active FDS, 8 GiB available memory and 5 GiB free disk'
    sleep 300
done
state 'STARTING 50 mm in uncapped idle scope'
bash scripts/idle_50.sh
state 'COMPLETED 50 mm and passed source audit'
