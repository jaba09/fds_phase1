"""Generate paired door-flow and temperature curves from completed cases."""
from vent_windows import root,read,Path,mean,at
import csv

def curves(name):
    fds=name=='extended'
    path=next((root/name).glob('*devc.csv')) if fds else Path('results/phase2')/name/'room.csv'
    d,u=read(path)
    t=d['Time']
    if fds:
        flux=[sum(max(0,-v) for v in sample) for sample in zip(*(d[f'm_{z}_{y}'] for z in range(10) for y in range(4)))]
    for a in range(0,120,5):
        b=a+5
        inflow=mean(t,flux,a,b,True) if fds else (at(t,d['in_kg'],b)-at(t,d['in_kg'],a))/5
        yield [a,b,inflow,mean(t,d['T_room_mean'],a,b,fds),mean(t,d['U_door_z1'],a,b,fds)]

def main():
    if not (root/'extended/run.log').read_text().endswith('completed\n'):
        raise ValueError('Run incomplete')
    series={k:list(curves(k)) for k in ['extended','probe','reservoir','mix']}
    colors=['#133f5c','#b34417','#8055ab','#00836d']
    with (root/'curves.csv').open('x') as out:
        w=csv.writer(out)
        w.writerow(['case','from_s','to_s','in_kg_s','T_room_C','u1_m_s'])
        for key,data in series.items():
            w.writerows([[key]+row for row in data])
    with (root/'ventilation.svg').open('x') as out:
        def draw(line): print(line,file=out)
        draw('<svg xmlns="http://www.w3.org/2000/svg" width="840" height="760" viewBox="0 0 840 760" font-family="sans-serif" fill="#16344a"><rect width="840" height="760" fill="white"/>')
        draw('<text x="34" y="35" font-size="21" font-weight="bold">Doorway exchange and room heating</text>')
        draw('<text x="34" y="60" font-size="14">20 cm grid · 5 s averages · positive velocity points out of the room</text>')
        for i,(label,col) in enumerate(zip(['FDS · tighter pressure','Baseline','Reservoir','Mixing'],colors)):
            draw(f'<text x="{36+201*i}" y="91" fill="{col}" font-size="15" font-weight="bold">{label}</text>')
        for i,(label,lo,hi) in enumerate([('Total incoming mass (kg/s)',0,1.2),('Room mean (°C)',0,160),('Velocity at 1 m, inside door (m/s)',-1,2)]):
            y0=140+i*202
            draw(f'<text x="34" y="{y0-13}" font-weight="bold" font-size="14">{label}</text>')
            def Y(v): return y0+138*(hi-v)/(hi-lo)
            for k in range(5):
                v=lo+(hi-lo)*k/4
                draw(f'<path d="M75 {Y(v)}h720" stroke="#d4e0e6"/><text x="65" y="{Y(v)+4}" text-anchor="end" font-size="12">{v:g}</text>')
            if lo<0:
                draw(f'<path d="M75 {Y(0)}h720" stroke="#637480" stroke-dasharray="4 4"/>')
            for j in range(0,121,20):
                draw(f'<text x="{75+6*j}" y="{y0+156}" font-size="12" text-anchor="middle">{j}</text>')
            for vals,col in zip(series.values(),colors):
                pts=' '.join(f'{75+3*(r[0]+r[1])},{Y(r[i+2]):.2f}' for r in vals)
                draw(f'<polyline points="{pts}" stroke="{col}" stroke-width="2.7" fill="none"/>')
        draw('<text x="434" y="738" text-anchor="middle" font-size="14">Time (s)</text></svg>')

if __name__=='__main__':
    main()
