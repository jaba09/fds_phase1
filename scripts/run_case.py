#!/usr/bin/env python3
"""Run exactly one generated case; preserve stdout, stderr, status and elapsed time."""
import argparse, json, os, re, shutil, subprocess, time
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path);p.add_argument('--fds',default='fds')
    p.add_argument('--threads',type=int,default=1);p.add_argument('--timeout',type=float,default=600)
    a=p.parse_args()
    if a.threads<1 or a.timeout<=0: p.error('threads and timeout must be positive')
    case=a.case.resolve()
    files=list(case.glob('*.fds'))
    if len(files)!=1: p.error('case directory must contain exactly one FDS input')
    exe=shutil.which(a.fds)
    if not exe: p.error('FDS not on PATH; use --fds /absolute/path/to/fds')
    status_file=case/'run_status.json'
    if status_file.exists() or (case/'fds_console.log').exists(): p.error('existing run; generate a new case directory to preserve prior results')
    env=dict(os.environ,OMP_NUM_THREADS=str(a.threads))
    start=time.monotonic(); rc=None; status='failed'
    with (case/'fds_console.log').open('w') as log:
        proc=subprocess.Popen([exe,files[0].name],cwd=case,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            rc=proc.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            import signal
            os.killpg(proc.pid,signal.SIGTERM)
            try: proc.wait(timeout=5)
            except subprocess.TimeoutExpired: os.killpg(proc.pid,signal.SIGKILL);proc.wait()
            rc=proc.returncode; status='timeout'
        except KeyboardInterrupt:
            import signal
            os.killpg(proc.pid,signal.SIGTERM);proc.wait();rc=proc.returncode;status='interrupted'
    elapsed=time.monotonic()-start
    out=case/(files[0].stem+'.out')
    console=(case/'fds_console.log').read_text(errors='replace')
    final=(out.read_text(errors='replace') if out.exists() else '')+'\n'+console
    if status not in ('timeout','interrupted'):
        status='completed' if rc==0 and re.search(r'STOP:\s*FDS completed successfully',final,re.I) else 'failed_or_unverified'
    report=dict(status=status,returncode=rc,elapsed_wall_s=elapsed,requested_threads=a.threads,allocated_thread_hours_estimate=elapsed*a.threads/3600,executable=exe,input=files[0].name)
    status_file.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
    raise SystemExit(0 if status=='completed' else 1)
if __name__=='__main__':main()
