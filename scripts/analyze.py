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


def integral(times, rates):
    """FDS rates describe the interval ending at their timestamp."""
    return math.fsum((b-a)*r for a,b,r in zip(times,times[1:],rates[1:]))


def ramp_average(a,b,steps):
    """Right-endpoint ramp on solver steps, weighted by step duration."""
    if a >= 1:
        return 1.
    edges = [a]+[s for s in steps if a<s<b]+[b]
    return integral(edges,[min(s,1.) for s in edges])/(b-a)


def ramp_steps(case,name,t):
    if 'DT_HRR=0.001,' in (case/(name+'.fds')).read_text():
        # Require one HRR row per solver step up to a recorded checkpoint
        # past the ramp. Refuse sparse output instead of inventing substeps.
        with (case/(name+'_steps.csv')).open() as f:
            rows = csv.reader(f)
            next(rows)
            next(rows)
            for row in rows:
                i,stamp = int(row[0]),float(row[3])
                if i>=len(t) or abs(t[i]-stamp)>6e-6:
                    raise ValueError('Startup HRR timestamps do not match step log')
                if stamp>1:
                    return list(t[1:i+1])
        raise ValueError('Missing post-ramp step checkpoint')
    # The 20 cm steps CSV becomes sparse after step 10. The next step
    # appears in the HRR file and is also resolved in the smoke history.
    with (case/(name+'_steps.csv')).open() as f:
        rows = csv.reader(f)
        next(rows)
        next(rows)
        steps = []
        for row in rows:
            if int(row[0]) != len(steps)+1:
                break
            steps.append(float(row[3]))
            if steps[-1]>=1:
                return steps
    if len(steps)!=10 or steps[-1]>=1:
        raise ValueError('Need consecutive solver timestamps through startup')
    near = [s for s in t if steps[-1]<s<1]
    if len(near)!=1 or abs(near[0]-2*steps[-1]+steps[-2])>2e-5:
        raise ValueError('Unresolved ramp steps. Supply per-step startup output.')
    return steps+near


def audit(case):
    from generate_cases import make_case
    meta = json.loads((case/'case.json').read_text())
    run = json.loads((case/'run_status.json').read_text())
    name = meta['chid']
    if meta['source_mode'] != 'convective_heat_only':
        raise ValueError('Heat-only audit requires prescribed flux')
    end, kw = meta['duration_s'], meta['nominal_kw']
    # Confirm the patch, constant spatial flux, ramp and probe definition.
    _, deck, _ = make_case(meta['dx_m'],kw,end,meta['roof'],False,name)
    def source_lines(text):
        return [s for s in text.splitlines() if 'SOURCE' in s or 'source_flux' in s
                or s.startswith('&RAMP')]
    if source_lines(deck)!=source_lines((case/(name+'.fds')).read_text()):
        raise ValueError('Unexpected source or probe definition')
    log = (case/(name+'.out')).read_text() + (case/'fds_console.log').read_text()
    d, units = read(case/(name+'_devc.csv'))
    h, hu = read(case/(name+'_hrr.csv'))
    t, q = h['Time'], h['Q_COND']
    steps = ramp_steps(case,name,t)
    times = d['Time']
    power = [-.16*x for x in d['source_flux']]
    expected = kw*(end-.5 if end >= 1 else end**2/2)
    discrete = kw*end*ramp_average(0,end,steps)
    energy = integral(times,power)
    def errors(ts,rates):
        return [abs(rates[0]/kw)]+[abs(r/kw-ramp_average(a,b,steps))
                for a,b,r in zip(ts,ts[1:],rates[1:])]
    source_error = max(errors(times,power))
    ramp_error = max(e for s,e in zip(t,errors(t,q)) if s<=1)
    global_heat = integral(t,q)
    total = integral(t,h['Q_TOTAL'])
    storage = integral(t,h['Q_ENTH'])
    checks = dict(
        completed=run['status']=='completed' and run['returncode']==0 and 'FDS completed successfully' in log,
        no_warnings='WARNING' not in log.upper(),
        units=all(hu[k]=='kW' for k in ('Q_COND','Q_TOTAL','Q_ENTH','Q_CONV','HRR'))
              and units['source_flux']=='kW/m2' and units['Time']==hu['Time']=='s',
        duration=all(v[0]==0 and abs(v[-1]-end)<1e-5 for v in (t,times)),
        global_startup=ramp_error<.005,
        source_history=source_error<.005,
        discrete_energy=abs(energy/discrete-1)<.01,
        continuous_energy=abs(energy/expected-1)<.01,
        global_energy_screen=abs(global_heat/expected-1)<.01,
        heat_only=max(map(abs,h['HRR']))<1e-6,
        room=min(d['T_room_mean'])> -273.15 and d['T_room_mean'][-1]>20)
    return dict(passed=all(checks.values()), checks=checks, wall_s=run['elapsed_wall_s'],
                source_kJ=energy, target_kJ=expected, discrete_target_kJ=discrete,
                source_error_fraction=energy/expected-1,
                max_ramp_error_fraction=ramp_error, max_source_error_fraction=source_error,
                domain_Q_COND_kJ=global_heat, domain_minus_source_kJ=global_heat-energy,
                domain_Q_CONV_kJ=integral(t,h['Q_CONV']), domain_Q_TOTAL_kJ=total,
                domain_Q_ENTH_kJ=storage, total_minus_storage_kJ=total-storage,
                residual_fraction_of_source=(total-storage)/energy if energy else None,
                final_room_C=d['T_room_mean'][-1], samples=len(times)), d, units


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
    p.add_argument('--diagnostic', action='store_true',
                   help='Allow a CSV comparison despite failed energy screens. Audit stays failed.')
    args = p.parse_args()
    report, *ref = audit(args.reference)
    if args.diagnostic:
        if not args.candidate or not args.candidate.is_file():
            p.error('--diagnostic requires a candidate CSV')
        report['diagnostic_only'] = True
    if args.candidate and (report['passed'] or args.diagnostic):
        if args.candidate.is_dir():
            other, *candidate = audit(args.candidate)
            if not other['passed']:
                raise ValueError('Candidate audit failed')
        else:
            candidate = read(args.candidate)
        report['comparison'] = compare(ref,candidate)
    print(json.dumps(report,indent=2))
    if args.diagnostic and not report['passed']:
        failed = {k for k,v in report['checks'].items() if not v}
        if failed <= {'continuous_energy','global_energy_screen'}:
            raise SystemExit(2)
    raise SystemExit(int(not report['passed']))
