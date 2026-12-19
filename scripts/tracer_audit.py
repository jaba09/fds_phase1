"""Independent cumulative pulse integrals and inventory checks, kg and s."""
from pathlib import Path
import math,csv,sys,json


def expected(mode,t):
    if mode=='zero':
        return 0.,0.
    soot=1e-4*min(4,max(0,t-.505))
    if mode=='paired':
        return soot,2*soot
    if mode=='pulse':
        return soot,2e-4*min(3,max(0,t-2.255))
    raise ValueError(mode)


def check(mode,rows):
    if len(rows)!=1001:
        raise ValueError('duration')
    report={}
    for i,r in enumerate(rows):
        if not all(math.isfinite(v) and v>=0 for v in r.values()) or abs(r['t']-.01*i)>1e-10:
            raise ValueError('time or bounds')
        if not max(r['max_soot'],r['max_CO'])<=r['max_sum']<=1:
            raise ValueError('mass fraction')
        if mode=='paired' and r['max_ratio_error']>1e-13:
            raise ValueError('ratio')
        if mode=='zero' and any(v for k,v in r.items() if k!='t'):
            raise ValueError('zero source')
    for j,key in enumerate(('soot','CO')):
        peak=prev=0.
        for i,r in enumerate(rows):
            target=expected(mode,i*.01)[j]
            out=r[key+'_out']
            if abs(r[key+'_in']-target)>1e-14 or out<prev:
                raise ValueError('source or export')
            peak=max(peak,abs(target-r[key+'_mass']-out))
            prev=out
        if peak>1e-13 or (mode!='zero' and not 0<out<target):
            raise ValueError('inventory')
        report[key]=dict(injected_kg=target,stored_kg=r[key+'_mass'],exported_kg=out,
            peak_balance_error_kg=peak,peak_fraction=max(x['max_'+key] for x in rows))
    report['peak_sum']=max(x['max_sum'] for x in rows)
    report['peak_departure_from_2to1']=max(x['max_ratio_error'] for x in rows)
    return report


if __name__=='__main__':
    mode=sys.argv[1]
    d=Path('results/phase11')/mode
    if not (d/'run.log').read_text().endswith('completed\n'):
        raise ValueError('run incomplete')
    with open('results/phase2/probe/room.csv','rb') as f:
        if (d/'room.csv').read_bytes()!=b''.join(next(f) for _ in range(1003)):
            raise ValueError('heat-only regression')
    with (d/'tracer.csv').open() as f:
        rows=[{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)]
    print(json.dumps(check(mode,rows),indent=2))
