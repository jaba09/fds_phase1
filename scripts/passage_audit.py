"""Timing and enthalpy reference sensitivity for the Phase 8 passage."""
import csv
from pathlib import Path
from analyze import read
from phase2 import mean
from vent_windows import at


def audit(d):
    t=d['Time']
    href=d['cv_hpassage'][0]/d['cv_mpassage'][0]
    net=[x-y for x,y in zip(d['h_net'],d['cv_hexit'])]
    mass=[x-y for x,y in zip(d['m_net'],d['cv_mexit'])]
    rows=[]
    for a,b in [(i,i+1) for i in range(10)]+[(0,10)]:
        def change(k):
            return at(t,d[k],b)-at(t,d[k],a)
        def integrate(v,interval=True):
            return (b-a)*mean(t,v,a,b,interval)
        dm=change('cv_mpassage')
        raw=change('cv_hpassage')
        stored=raw-href*dm
        incoming=integrate(net)
        m=integrate(mass)
        rows.append(dict(start=a,end=b,stored_kJ=stored,net_kJ=incoming,
            residual_kJ=incoming-stored,raw_residual_kJ=incoming+href*m-raw,
            mass_residual_kg=m-dm,linear_kJ=integrate(net,False)-stored,
            left_kJ=integrate([net[0]]+net[:-1])-stored,
            next_kJ=integrate(net[1:]+[net[-1]])-stored))
    for k in list(rows[-1])[2:]:
        if abs(sum(r[k] for r in rows[:-1])-rows[-1][k])>1e-8:
            raise ValueError(k)
    return rows


if __name__=='__main__':
    root=Path('results/phase8')
    data,_=read(root/'pilot/vent_10_devc.csv')
    rows=audit(data)
    if abs(rows[-1]['residual_kJ']+4.34319454)>1e-5:
        raise ValueError('Pilot regression')
    with (root/'timing.csv').open('x') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
