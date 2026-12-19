"""Time-integrated door exchange and room inventory comparisons."""
import csv
import json
from bisect import bisect_left
from pathlib import Path
from phase2 import mean,read
from door_budget import budget

root=Path('results/phase3')
periods=[(0,10),(0,30),(30,60),(60,90),(90,120),(0,120)]


def at(t,y,x):
    i=bisect_left(t,x)
    if i>=len(t) or x<t[0]:
        raise ValueError('Missing endpoint')
    if x==t[i]:
        return y[i]
    return y[i-1]+(y[i]-y[i-1])*(x-t[i-1])/(t[i]-t[i-1])


def summarize(name,d,reference):
    t=d['Time']
    if reference:
        profiles=[[d[f'm_{z}_{y}'] for y in range(4)] for z in range(10)]
        incoming=[sum(max(-v,0) for v in sample) for sample in zip(*(f for row in profiles for f in row))]
        outgoing=[sum(max(v,0) for v in sample) for sample in zip(*(f for row in profiles for f in row))]
    rows=[]
    for a,b in periods:
        def avg(series):
            return mean(t,series,a,b,reference)
        def delta(k):
            return at(t,d[k],b)-at(t,d[k],a)
        if reference:
            mi,mo,heat=avg(incoming),avg(outgoing),avg(d['h_net'])
            residual=delta('room_mass')+(b-a)*avg(d['m_net'])
        else:
            mi,mo,heat=delta('in_kg')/(b-a),delta('out_kg')/(b-a),delta('export_J')/(1000*(b-a))
            residual=delta('mass')+delta('net_export_kg')
        rows.append([name,a,b,mi,mo,mo-mi,heat,residual,avg(d['T_room_mean']),avg(d['U_door_z1'])])
    return rows


def main():
    case=root/'extended'
    report=budget(case)
    if not report['face_sums_pass'] or not (case/'run.log').read_text().endswith('completed\n'):
        raise ValueError('Incomplete reference')
    data,_=read(next(case.glob('*devc.csv')))
    rows=summarize('fds20_extended',data,True)
    for name in ['probe','mix','reservoir']:
        d,_=read(Path('results/phase2')/name/'room.csv')
        rows+=summarize(name,d,False)
    with (root/'windows.csv').open('x') as f:
        w=csv.writer(f)
        w.writerow(['case','start_s','end_s','in_kg_s','out_kg_s','net_kg_s','net_kW','inventory_residual_kg','room_C','u1_m_s'])
        w.writerows(rows)
    with (root/'height.csv').open('x') as f:
        w=csv.writer(f)
        w.writerow(['start_s','end_s','height_m','net_kg_s','net_kW'])
        for a,b in periods:
            for z in range(10):
                w.writerow([a,b,(z+.5)*.2,*[sum(mean(data['Time'],data[f'{stem}_{z}_{y}'],a,b,True)
                               for y in range(4)) for stem in ('m','h')]])

if __name__=='__main__':
    main()
