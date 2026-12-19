"""Generate and audit a short Phase 4 derivative. Coordinates in 20 cm cells."""
import csv
import json
import re
import sys
from itertools import product
from pathlib import Path
from analyze import read, integral

base=Path('results/phase4/fds20/vent_120.fds')
domain=(-4,26,-4,16,0,16)
boxes=dict(room=(0,18,0,12,0,12),passage=(18,19,4,8,0,10),
           west=(-4,-1,-4,16,0,16),east=(19,26,-4,16,0,16),
           south=(-1,19,-4,-1,0,16),north=(-1,19,13,16,0,16),
           ledge=(18,19,0,12,12,13),above=(-1,19,-1,13,13,16))
openings=dict(exit=(0,(19,19,4,8,0,10)))
for i,axis in enumerate('XYZ'):
    for side in (0,1):
        if i==2 and side==0:
            continue
        plane=list(domain)
        plane[2*i+1-side]=plane[2*i+side]
        openings[axis+str(side)]=(i,plane)


def cells(b):
    return set(product(*(range(a,z) for a,z in zip(b[::2],b[1::2]))))


def verify(deck):
    def indices(x):
        v=float(x)*5
        if abs(round(v)-v)>1e-8:
            raise ValueError('Off-grid boundary')
        return round(v)
    def bounds(s):
        return tuple(map(indices,s.split(',')))
    mesh=re.search(r'&MESH IJK=30,20,16, XB=([^ /]+)',deck)
    if not mesh or bounds(mesh[1])!=domain:
        raise ValueError('Unexpected mesh')
    fluid=cells(domain)
    for obst in re.findall(r'&OBST XB=([^ ]+), SURF_ID=',deck):
        fluid-=cells(bounds(obst))
    total=set()
    for name,b in boxes.items():
        group=cells(b)
        if not group or group & total or group-fluid:
            raise ValueError(name)
        total.update(group)
    if total!=fluid:
        raise ValueError('Incomplete tiling')
    return len(total)


def devices():
    def dev(name,b,q,stat):
        xb=','.join(f'{v/5:g}' for v in b)
        return f"&DEVC ID='cv_{name}', XB={xb}, QUANTITY='{q}', SPATIAL_STATISTIC='{stat} INTEGRAL' /"
    for name,b in dict(boxes,whole=domain).items():
        for key,q in [('m','DENSITY'),('h','SENSIBLE ENTHALPY')]:
            yield dev(key+name,b,q,'VOLUME')
    planes=dict(openings)
    for i,j in product(range(18),range(12)):
        planes[f'z{i}_{j}']=(2,(i,i+1,j,j+1,6,6))
    for name,(axis,b) in planes.items():
        for key,q in [('m','TOTAL MASS'),('h','ENTHALPY')]:
            yield dev(key+name,b,q+' FLUX '+'XYZ'[axis],'AREA')


def metadata(dest):
    meta=json.loads(base.with_name("case.json").read_text())
    meta.update(chid="vent_10",duration_s=10)
    with (dest/"case.json").open("x") as stream:
        json.dump(meta,stream,indent=2)


def generate(dest):
    deck=base.read_text()
    print('Fluid cells',verify(deck))
    extra=list(devices())
    print('Added devices',len(extra))
    if deck.count('&TAIL /')!=1 or deck.count('T_END=120 ')!=1:
        raise ValueError('Unexpected deck')
    dest.mkdir()
    metadata(dest)
    (dest/'vent_10.fds').write_text(deck.replace('vent_120','vent_10').replace(
        'T_END=120 ','T_END=10 ').replace('&TAIL /','\n'.join(extra)+'\n&TAIL /'))


def residuals(source,door,exit_flow,outer,room,passage,exterior,whole):
    return dict(room=source-door-room,passage=door-exit_flow-passage,
                exterior=exit_flow-outer-exterior,whole=source-outer-whole,
                partition=room+passage+exterior-whole)


def analyze(d):
    t=d['Time']
    def rate(k):
        return integral(t,d[k])
    def delta(k):
        return d[k][-1]-d[k][0]
    href=d['cv_hroom'][0]/d['cv_mroom'][0]
    # Infer the vertical density ratio from the 12 initial room layers.
    layer=[d[f'layer_mass_{i}'][0]/216 for i in range(12)]
    ratio=(layer[-1]/layer[0])**(1/11)
    profile=[layer[0]*ratio**i for i in range(16)]
    if max(abs(x/y-1) for x,y in zip(layer,profile))>1e-6:
        raise ValueError('Initial density profile')
    for name,b in boxes.items():
        expected=sum(profile[z] for x,y,z in cells(b))
        if abs(d['cv_m'+name][0]/expected-1)>1e-6:
            raise ValueError('Initial volume mismatch '+name)
    if abs(d["cv_mwhole"][0]-sum(d["cv_m"+n][0] for n in boxes))>1e-4:
        raise ValueError("Initial whole mass mismatch")
    rows=[]
    for key in 'mh':
        prefix='cv_'+key
        def inventory(name):
            return delta(prefix+name)-(href*delta('cv_m'+name) if key=='h' else 0)
        source=-.16*rate('source_flux') if key=='h' else 0
        outer=sum((1 if n.endswith('1') else -1)*rate(prefix+n)
                  for n in openings if n!='exit')
        args=dict(source=source,door=rate(key+'_net'),exit_flow=rate(prefix+'exit'),
                  outer=outer,room=inventory('room'),passage=inventory('passage'),
                  exterior=sum(inventory(n) for n in boxes if n not in ('room','passage')),
                  whole=inventory('whole'))
        errors=residuals(**args)
        if abs(errors['partition'])>(.01 if key=='h' else .0001):
            raise ValueError(errors)
        rows.append(dict(unit='kJ' if key=='h' else 'kg',**args,
                         **{'residual_'+k:v for k,v in errors.items()}))
    up=down=heat_up=heat_down=0.
    for i,j in product(range(18),range(12)):
        face=f'z{i}_{j}'
        for a,b,m,h in zip(t,t[1:],d['cv_m'+face][1:],d['cv_h'+face][1:]):
            up+=max(m,0)*(b-a)
            down+=max(-m,0)*(b-a)
            heat_up+=max(h,0)*(b-a)
            heat_down+=max(-h,0)*(b-a)
    if abs(heat_up-heat_down-rate('layer_up_5'))>.001:
        raise ValueError('Horizontal heat sum')
    return rows,dict(up_kg=up,down_kg=down,positive_kJ=heat_up,negative_magnitude_kJ=heat_down)


if __name__=='__main__':
    mode,path=sys.argv[1:]
    dest=Path(path)
    if mode=='generate':
        generate(dest)
    elif mode=='audit':
        d,u=read(dest/'vent_10_devc.csv')
        if d['Time'][0]!=0 or d['Time'][-1]!=10:
            raise ValueError('Incomplete pilot')
        for line in devices():
            name=line.split("'")[1]
            unit=('kg' if name[3]=='m' else 'kJ') if 'VOLUME' in line else ('kg/s' if name[3]=='m' else 'kW')
            if u[name]!=unit:
                raise ValueError(name)
        rows,gross=analyze(d)
        for file,data in [('budget',rows),('exchange',[gross])]:
            with (dest/(file+'.csv')).open('x') as stream:
                writer=csv.DictWriter(stream,fieldnames=data[0])
                writer.writeheader()
                writer.writerows(data)
    else:
        raise ValueError(mode)
