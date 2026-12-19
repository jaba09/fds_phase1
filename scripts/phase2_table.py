"""Write the diagnostics table for the Phase 2 single-factor runs."""
import csv
from pathlib import Path
from phase2 import mean,read

root=Path('results/phase2')
import sys
out=root/(sys.argv[1] if len(sys.argv)>1 else 'b')


def summarize(name):
    folder=root/name
    data,_=read(folder/'room.csv')
    t=data['Time']
    assert t[0]==0 and t[-1]==120
    def avg(k):
        return mean(t,data[k],90,120,False)
    def rate(k):
        return (data[k][-1]-data[k][t.index(90)])/30
    row=dict(run=name)
    for k in ('T_room_mean','T_center_z2.2','U_door_z1','cell09','cell11','face09','face11','axis21','axis23'):
        row[k]=avg(k)
    for k in ('in_kg','out_kg','storage_J','export_J'):
        row[k+'_per_s']=rate(k)
    if abs(rate('storage_J')+rate('export_J')-100000)>1e-3:
        raise ValueError('Heat budget')
    if abs(rate('mass')+rate('out_kg')-rate('in_kg'))>1e-8:
        raise ValueError('Mass budget')
    if 'slice_0' in data:
        indices=[t.index(i) for i in range(90,121)]
        points=[(.2*x+.1,sum(data[f'slice_{x}'][i] for i in indices)/len(indices)) for x in range(18)]
        row['peak_x'],row['peak_C']=max(points,key=lambda p:p[1])
    else:
        row.update(peak_x='',peak_C='')
        points=[]
    with (folder/'errors.csv').open() as f:
        errors={r['probe']:float(r['rmse']) for r in csv.DictReader(f) if r['grid_cm']=='5'}
    for key in ('T_room_mean','T_center_z2.2','U_door_z1'):
        row['rms_'+key]=errors[key]
    return row,points


def main():
    profiles={}
    for dx in ('0.2','0.1','0.05'):
        with (out/'slices.csv').open() as f:
            profiles[dx]=[(float(r['x']),float(r['mean_C'])) for r in csv.DictReader(f) if r['dx']==dx]
    rows=[]
    for name in ['half','probe','inlet','mix']:
        if not (root/name/'errors.csv').exists():
            continue
        row,points=summarize(name)
        rows.append(row)
        if points:
            profiles[name]=points
    with (out/'summary.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    with (out/'plume.svg').open('x') as f:
        def emit(s): print(s,file=f)
        emit('<svg xmlns="http://www.w3.org/2000/svg" width="860" height="460" viewBox="0 0 860 460" font-family="sans-serif" fill="#17344a"><rect width="100%" height="100%" fill="white"/>')
        emit('<text x="32" y="34" font-size="21" font-weight="bold">Temperature across the room at 1.0–1.2 m height</text>')
        emit('<text x="32" y="58" font-size="14">Center slice · 31 snapshots, 90–120 s · floor heater shaded · door on right</text>')
        top=50*(1+int(max(v for points in profiles.values() for _,v in points)/50))
        def X(x):return 65+210*x
        def Y(y):return 380-260*y/top
        emit(f'<rect x="{X(1.6)}" y="120" width="84" height="260" fill="#fff1df"/>')
        for v in range(0,top+1,50):
            emit(f'<path d="M65 {Y(v)}h756" stroke="#d3dfe4"/><text x="55" y="{Y(v)+4}" text-anchor="end" font-size="12">{v}°</text>')
        for i in range(7):
            emit(f'<text x="{X(.6*i)}" y="405" text-anchor="middle" font-size="13">{.6*i:.1f}</text>')
        emit('<text x="440" y="438" text-anchor="middle" font-size="14">Distance from back wall (m) · Temperature in °C</text>')
        styles={'0.2':('FDS 20 cm','#6b8bae'),'0.1':('FDS 10 cm','#3777ae'),'0.05':('FDS 5 cm','#004f70'),
                'probe':('Baseline','#c35018'),'inlet':('Inlet','#7a509b'),'mix':('Mixing','#00866a')}
        for i,(key,points) in enumerate(profiles.items()):
            label,col=styles[key]
            coords=' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in points)
            dash='stroke-dasharray="6 3"' if i>=3 else ''
            emit(f'<polyline points="{coords}" stroke="{col}" stroke-width="2.4" fill="none" {dash}/>')
            emit(f'<text x="{55+132*i}" y="91" fill="{col}" font-size="14" font-weight="bold">{label}</text>')
        emit('</svg>')


if __name__=='__main__':
    main()
