#!/usr/bin/env python3
"""Generate ISO 9705-sized idealized thermal-source benchmarks (SI units)."""
from pathlib import Path
import argparse, json

DOMAIN = (-0.8, 5.2, -0.8, 3.2, 0.0, 3.2)
ROOM = (0, 3.6, 0, 2.4, 0, 2.4)
def fmt(values): return ','.join(f'{v:.6g}' for v in values)
def nl(kind, **kwargs):
    return '&'+kind+' '+', '.join(f'{k}={v}' for k,v in kwargs.items())+' /'
def q(s): return "'"+s+"'"
def make_case(dx, kw, duration, roof=False, combustion=False, name=None):
    if dx not in (0.025,0.05,0.1,0.2): raise ValueError('unsupported grid')
    if kw <= 0 or duration <= 0: raise ValueError('positive heat and duration required')
    ijk = [round((b-a)/dx) for a,b in zip(DOMAIN[::2],DOMAIN[1::2])]
    chid = name or f"iso_{'burner' if combustion else 'heat'}_{kw:g}kw_{round(dx*1000)}mm_{'roof' if roof else 'door'}"
    if not all(c.isalnum() or c in '_-' for c in chid): raise ValueError('invalid case id')
    lines = [nl('HEAD', CHID=q(chid), TITLE=q('ISO sized idealized transport benchmark')),
      nl('MESH', IJK=fmt(ijk), XB=fmt(DOMAIN)),
      nl('TIME', T_END=duration), nl('MISC', TMPA=20.0), nl('DUMP', DT_DEVC=0.25, DT_SLCF=1.0),
      nl('RADI', RADIATION='.FALSE.'),
      nl('SURF',ID=q('INSULATED'),ADIABATIC='.TRUE.',DEFAULT='.TRUE.')]
    if combustion:
        lines += [nl('REAC',FUEL=q('PROPANE'),SOOT_YIELD=0.01,CO_YIELD=0.005),
                  nl('SURF',ID=q('SOURCE'),HRRPUA=kw/0.16,RAMP_Q=q('START'))]
    else:
        lines += [nl('SURF',ID=q('SOURCE'),CONVECTIVE_HEAT_FLUX=kw/0.16,RAMP_Q=q('START'))]
    lines += [nl('RAMP',ID=q('START'),T=0,F=0),nl('RAMP',ID=q('START'),T=1,F=1)]
    walls = [(-.2,0,-.2,2.6,0,2.6),(0,3.8,-.2,0,0,2.6),(0,3.8,2.4,2.6,0,2.6),
             (3.6,3.8,0,.8,0,2.4),(3.6,3.8,1.6,2.4,0,2.4),(3.6,3.8,.8,1.6,2,2.4)]
    if roof:
        walls += [(0,1.6,0,2.4,2.4,2.6),(2,3.6,0,2.4,2.4,2.6),
                  (1.6,2,0,1,2.4,2.6),(1.6,2,1.4,2.4,2.4,2.6)]
    else: walls += [(0,3.6,0,2.4,2.4,2.6)]
    # All solid faces align on every supported mesh. Interior doorway x=3.6.
    lines += [nl('OBST',XB=fmt(w),SURF_ID=q('INSULATED')) for w in walls]
    lines += [nl('VENT',MB=q(face),SURF_ID=q('OPEN')) for face in ('XMIN','XMAX','YMIN','YMAX','ZMAX')]
    lines += [nl('VENT',XB='1.6,2,1,1.4,0,0',SURF_ID=q('SOURCE'))]
    for z in (.3,.6,1,1.4,1.8,2.2):
        lines += [nl('DEVC',ID=q(f'T_center_z{z:g}'),XYZ=fmt((1.8,1.2,z)),QUANTITY=q('TEMPERATURE')),
                  nl('DEVC',ID=q(f'U_door_z{z:g}'),XYZ=fmt((3.5,1.2,z)),QUANTITY=q('U-VELOCITY'))] if z<2 else [nl('DEVC',ID=q(f'T_center_z{z:g}'),XYZ=fmt((1.8,1.2,z)),QUANTITY=q('TEMPERATURE'))]
    lines += [nl('DEVC',ID=q('T_room_mean'),XB=fmt(ROOM),QUANTITY=q('TEMPERATURE'),SPATIAL_STATISTIC=q('VOLUME MEAN')),
              nl('DEVC',ID=q('source_flux'),XYZ='1.8,1.2,0',QUANTITY=q('CONVECTIVE HEAT FLUX'),IOR=3)]
    for quantity in ('TEMPERATURE','DENSITY','U-VELOCITY','V-VELOCITY','W-VELOCITY'):
        lines += [nl('SLCF',PBY=1.2,QUANTITY=q(quantity),CELL_CENTERED='.TRUE.')]
    if combustion:
        for species in ('SOOT','CARBON MONOXIDE','CARBON DIOXIDE','OXYGEN'):
            lines += [nl('SLCF',PBY=1.2,QUANTITY=q('MASS FRACTION'),SPEC_ID=q(species),CELL_CENTERED='.TRUE.'),
                      nl('DEVC',ID=q(species.replace(' ','_')+'_upper'),XYZ='1.8,1.2,2.2',QUANTITY=q('MASS FRACTION'),SPEC_ID=q(species))]
    lines += ['&TAIL /']
    meta = dict(chid=chid,dx_m=dx,nominal_kw=kw,duration_s=duration,source_mode='propane_burner' if combustion else 'convective_heat_only',roof=roof,mesh_ijk=ijk,cells=ijk[0]*ijk[1]*ijk[2],room_cells=round(3.6/dx)*round(2.4/dx)**2,room_bounds=ROOM,domain_bounds=DOMAIN)
    return chid,'\n'.join(lines)+'\n',meta

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=Path('cases'))
    p.add_argument('--dx',type=float,nargs='+',default=[.2,.1,.05])
    p.add_argument('--kw',type=float,nargs='+',default=[100])
    p.add_argument('--duration',type=float,default=120)
    p.add_argument('--roof',action='store_true');p.add_argument('--combustion',action='store_true')
    p.add_argument('--smoke-test',action='store_true',help='3 seconds physical time at 20 cm; heat-only')
    a=p.parse_args()
    settings=[(.2,100,3,False,False,'smoke_test')] if a.smoke_test else [(d,k,a.duration,a.roof,a.combustion,None) for d in a.dx for k in a.kw]
    for st in settings:
        chid,body,meta=make_case(*st); dest=a.out/chid
        if dest.exists(): raise SystemExit(f'Refusing to overwrite {dest}')
        dest.mkdir(parents=True)
        (dest/(chid+'.fds')).write_text(body)
        (dest/'case.json').write_text(json.dumps(meta,indent=2)+'\n')
        print(f'{dest}: {meta["cells"]:,} cells')
if __name__=='__main__':main()
