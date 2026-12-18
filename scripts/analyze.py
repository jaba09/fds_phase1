"""Audit heat-only runs and compare matching devices on reference timestamps."""
import argparse, csv, json, math
from bisect import bisect_left
from pathlib import Path


def read(path):
    with path.open() as f:
        rows = csv.reader(f)
        units, names = [list(map(str.strip, next(rows))) for _ in range(2)]
        data = [list(map(float, row)) for row in rows if row]
    if (len(data) < 2 or len(set(names)) != len(names) or len(units) != len(names)
            or any(len(row) != len(names) or not all(map(math.isfinite, row)) for row in data)
            or any(a[0] >= b[0] for a, b in zip(data, data[1:]))):
        raise ValueError(f'Invalid history {path}')
    return dict(zip(names, zip(*data))), dict(zip(names, units))


def audit(case):
    meta = json.loads((case/'case.json').read_text())
    run = json.loads((case/'run_status.json').read_text())
    name = meta['chid']
    if meta['source_mode'] != 'convective_heat_only':
        raise ValueError('Heat-only audit requires prescribed flux')
    log = (case/(name+'.out')).read_text() + (case/'fds_console.log').read_text()
    d, units = read(case/(name+'_devc.csv'))
    h, hu = read(case/(name+'_hrr.csv'))
    t, q = h['Time'], h['Q_COND']
    energy = sum((b-a)*(x+y)/2 for a,b,x,y in zip(t,t[1:],q,q[1:]))
    end, kw = meta['duration_s'], meta['nominal_kw']
    expected = kw*(end-.5 if end >= 1 else end**2/2)
    error = max(abs(x/kw-min(s,1)) for s,x in zip(t,q))
    checks = [
        run['status']=='completed', run['returncode']==0, 'FDS completed successfully' in log,
        'WARNING' not in log.upper(), hu['Q_COND']=='kW', units['source_flux']=='kW/m2',
        all(v[0]==0 and abs(v[-1]-end)<1e-5 for v in (t,d['Time'])),
        error < .005, abs(energy/expected-1)<.01,
        abs(-.16*d['source_flux'][-1]/kw-1)<.005, max(map(abs,h['HRR']))<1e-6,
        min(d['T_room_mean'])> -273.15, d['T_room_mean'][-1]>20]
    return dict(passed=all(checks), wall_s=run['elapsed_wall_s'], source_kJ=energy,
                target_kJ=expected, max_ramp_error_fraction=error,
                final_room_C=d['T_room_mean'][-1], samples=len(d['Time'])), d, units


def compare(ref, candidate):
    a, ua = ref
    b, ub = candidate
    t = b['Time']
    if t[0]>a['Time'][0] or t[-1]<a['Time'][-1] or ua['Time']!=ub['Time']:
        raise ValueError('Candidate must cover reference interval in matching units')
    metrics = {}
    for key in sorted((a.keys() & b.keys())-{'Time','source_flux'}):
        if ua[key]!=ub[key]:
            raise ValueError(key)
        errors = []
        for s, value in zip(a['Time'],a[key]):
            i = max(1,bisect_left(t,s))
            x,y = b[key][i-1:i+1]
            errors.append(x+(y-x)*(s-t[i-1])/(t[i]-t[i-1])-value)
        n = len(errors)
        metrics[key] = dict(unit=ua[key], bias=sum(errors)/n, mae=sum(map(abs,errors))/n,
                            rmse=math.sqrt(sum(e*e for e in errors)/n))
    if not metrics:
        raise ValueError('No matching devices')
    return metrics


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('reference', type=Path)
    p.add_argument('candidate', nargs='?', type=Path)
    args = p.parse_args()
    report, *ref = audit(args.reference)
    if args.candidate and report['passed']:
        if args.candidate.is_dir():
            other, *candidate = audit(args.candidate)
            if not other['passed']:
                raise ValueError('Candidate audit failed')
        else:
            candidate = read(args.candidate)
        report['comparison'] = compare(ref,candidate)
    print(json.dumps(report,indent=2))
    raise SystemExit(int(not report['passed']))
