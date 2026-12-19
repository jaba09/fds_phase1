"""Instrument a fresh 20 cm reference with one integral per doorway face."""
import sys,json
from pathlib import Path
from generate_cases import make_case

def prepare(dest,end,tight=False):
    name,deck,meta=make_case(.2,100,end,name='vent_'+str(end))
    deck=deck.replace('&DUMP DT_DEVC=0.25','&DUMP DT_HRR=0.001, DT_DEVC=0.001')
    if tight=='extended':
        deck=deck.replace('&MISC', '&PRES VELOCITY_TOLERANCE=0.0001, MAX_PRESSURE_ITERATIONS=300 /\n&MISC')
    elif tight=='strict':
        deck=deck.replace('&MISC', '&PRES VELOCITY_TOLERANCE=0.0001, MAX_PRESSURE_ITERATIONS=100 /\n&MISC')
    elif tight=='tight':
        deck=deck.replace('&MISC', '&PRES VELOCITY_TOLERANCE=0.001, MAX_PRESSURE_ITERATIONS=10 /\n&MISC')
    devices=[]
    for label,q in [('m','TOTAL MASS FLUX X'),('h','ENTHALPY FLUX X')]:
        for z in range(10):
            for y in range(4):
                xb=f'3.6,3.6,{(4+y)/5:g},{(5+y)/5:g},{z/5:g},{(z+1)/5:g}'
                devices.append(f"&DEVC ID='{label}_{z}_{y}', XB={xb}, QUANTITY='{q}', SPATIAL_STATISTIC='AREA INTEGRAL' /")
        devices.append(f"&DEVC ID='{label}_net', XB=3.6,3.6,0.8,1.6,0,2, QUANTITY='{q}', SPATIAL_STATISTIC='AREA INTEGRAL' /")
    devices.append("&DEVC ID='room_mass', XB=0,3.6,0,2.4,0,2.4, QUANTITY='DENSITY', SPATIAL_STATISTIC='VOLUME INTEGRAL' /")
    for x,label in [(3.4,'inner'),(3.6,'wall'),(3.8,'outer')]:
        devices.append(f"&DEVC ID='mass_{label}', XB=0,{x},0,2.4,0,2.4, QUANTITY='DENSITY', SPATIAL_STATISTIC='VOLUME INTEGRAL' /")
        devices.append(f"&DEVC ID='flow_{label}', XB={x},{x},0,2.4,0,2.4, QUANTITY='TOTAL MASS FLUX X', SPATIAL_STATISTIC='AREA INTEGRAL' /")
    for label,bounds in [('core',[.2,3.4,.2,2.2,.2,2.2]),('room',[0,3.6,0,2.4,0,2.4])]:
        xb=','.join(map(str,bounds))
        devices.append(f"&DEVC ID='inventory_{label}', XB={xb}, QUANTITY='DENSITY', SPATIAL_STATISTIC='VOLUME INTEGRAL' /")
        for i,axis in enumerate('XYZ'):
            for side in [0,1]:
                plane=bounds.copy()
                plane[2*i+1-side]=plane[2*i+side]
                xb=','.join(map(str,plane))
                devices.append(f"&DEVC ID='{label}_{axis}{side}', XB={xb}, QUANTITY='TOTAL MASS FLUX {axis}', SPATIAL_STATISTIC='AREA INTEGRAL' /")
    dest.mkdir()
    (dest/(name+'.fds')).write_text(deck.replace('&TAIL /','\n'.join(devices)+'\n&TAIL /'))
    (dest/'case.json').write_text(json.dumps(meta,indent=2))

if __name__=='__main__':
    prepare(Path(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else False)
