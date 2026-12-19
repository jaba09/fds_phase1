"""Render last-window diagnostics using only the archived analysis tables."""
import csv,sys
from pathlib import Path


def main(folder):
    with (folder/'profiles.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['start']=='90']
    if len(rows) not in (24,36,48):
        raise ValueError('Missing layers')
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="530" viewBox="0 0 990 530" font-family="DejaVu Sans,sans-serif" fill="#14344a"><rect width="990" height="530" fill="white"/>']
    def text(x,y,label,size=13,bold=400,anchor='start',color='#14344a'):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{bold}" fill="{color}">{label}</text>')
    text(32,38,'Where the heat leaves the room',24,700)
    text(32,65,'90–120 s averages  ·  20 cm layers  ·  Positive flow points out of the room',14)
    colors={'FDS':'#006c73','baseline':'#c44c16'}
    labels=['FDS · tighter pressure','Prototype · baseline','Face filter','Vertical mixing']
    if len(rows)==36:
        colors={'FDS':'#006c73','control':'#c44c16','lateral':'#67569c'}
        labels=['FDS · tighter pressure','Prototype · baseline','Lateral mixing']
    if len(rows)==48:
        colors.update(filter='#67569c',vertical='#2764bf')
    for i,(name,col) in enumerate(colors.items()):
        text(32+239*i,96,labels[i],15,700,color=col)
    panels=[('temp_C','Layer temperature (°C)',0,240,2.4),
            ('door_kg_s','Door mass flow (kg/s)',-.4,.4,2),
            ('door_kW','Door heat flow (kW)',-20,80,2)]
    for j,(key,label,lo,hi,zmax) in enumerate(panels):
        if len(rows)==36 and key=="door_kg_s":lo,hi=-.5,.5
        left=68+j*311
        def X(v):return left+244*(v-lo)/(hi-lo)
        def Y(z):return 438-120*z
        text(left,130,label,15,700)
        for k in range(7):
            z=k*.4
            if z>zmax+.01:continue
            y=Y(z)
            s.append(f'<path d="M{left} {y}h244" stroke="#dbe4e6"/>')
            text(left-7,y+4,f'{z:.1f}',11,anchor='end')
        for k in range(6 if j==2 else 5):
            n=5 if j==2 else 4
            v=lo+k*(hi-lo)/n
            text(X(v),459,f'{v:g}',11,anchor='middle')
        s.append(f'<path d="M{X(0)} {Y(zmax)}V438" stroke="#7f9ba2"/>')
        if j: text(left+122,168,'Door top at 2 m',12,anchor='middle')
        for name,col in colors.items():
            points=[]
            for row in rows:
                z=float(row['z_m'])
                if row['case']!=name or z>zmax: continue
                v=float(row[key])
                if not lo<=v<=hi:raise ValueError((key,v))
                points.append((X(v),Y(z)))
            xy=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
            s.append(f'<polyline points="{xy}" stroke="{col}" stroke-width="2.5" fill="none"/>')
            for x,y in points:
                s.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{col}"/>')
    text(32,491,'Vertical axes show height above the floor (m). Each door value integrates one full-width strip.',13)
    text(32,513,'FDS includes conduction in the reported heat flux. The prototype exports sensible heat by advection only.',12)
    s.append('</svg>')
    with (folder/'layers.svg').open('x') as stream:
        stream.write('\n'.join(s))


if __name__=='__main__':
    main(Path(sys.argv[1]))
