"""Audit the archived Phase 4 nested energy diagnostics, all energies in kJ."""
import csv
from pathlib import Path
from math import fsum
from analyze import read
from layer_analysis import fds_input, heater, windows
from phase2 import mean
from vent_windows import at


def bridge(a,b,d,h):
    t=d['Time']
    def integrate(data,key,interval=True):
        return mean(data['Time'],data[key],a,b,interval)*(b-a)
    def change(key):
        return at(t,d[key],b)-at(t,d[key],a)
    raw=fsum(change(f'layer_energy_{k}') for k in range(12))
    ambient=fsum(change(f'layer_mass_{k}')*d[f'layer_energy_{k}'][0]/
                 d[f'layer_mass_{k}'][0] for k in range(12))
    stored=raw-ambient
    door=integrate(d,'h_net')
    faces=fsum(integrate(d,f'h_{i}_{j}') for i in range(10) for j in range(4))
    source=-.16*integrate(d,'source_flux')
    nominal=heater(b)-heater(a)
    cond,conv,total,enth=[integrate(h,key) for key in ('Q_COND','Q_CONV','Q_TOTAL','Q_ENTH')]
    pieces=dict(ramp=nominal-source,source_minus_cond=source-cond,
                domain_other=cond+conv-total,domain_residual=total-enth,
                storage_difference=enth-stored,export_difference=-conv-door)
    gap=nominal-door-stored
    if abs(fsum(pieces.values())-gap)>1e-8 or abs(door-faces)>0.001:
        raise ValueError('Nested balance or door sum failed')
    return dict(start=a,end=b,nominal=nominal,source=source,door=door,raw_change=raw,
                ambient_change=ambient,stored=stored,gap=gap,source_gap=source-door-stored,
                door_linear_delta=integrate(d,'h_net',False)-door,door_minus_faces=door-faces,
                **pieces)


def main():
    folder=Path('results/phase4/fds20')
    d,_=fds_input(folder)
    h,u=read(folder/'vent_120_hrr.csv')
    offset=max(abs(x-y) for x,y in zip(h['Time'],d['Time'],strict=True))
    print('Maximum timestamp offset in seconds',offset)
    if offset>2e-5 or any(u[k]!='kW' for k in ('Q_COND','Q_CONV','Q_TOTAL','Q_ENTH')):
        raise ValueError('Unexpected HRR sampling or units')
    rows=[bridge(a,b,d,h) for a,b in windows]
    with open('results/phase4/analysis/summary.csv') as f:
        ref=[r for r in csv.DictReader(f) if r['case']=='FDS']
    if len(ref)!=len(rows):
        raise ValueError('Missing windows')
    for r,s in zip(rows,ref):
        if abs(r['gap']-float(s['residual_kW'])*(r['end']-r['start']))>.001:
            raise ValueError('Phase 4 mismatch')
    for k in list(rows[0])[2:]:
        if abs(fsum(r[k] for r in rows[:-1])-rows[-1][k])>1e-6:
            raise ValueError(k)
    with open('results/phase7/bridge.csv','x') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__=='__main__':
    main()
