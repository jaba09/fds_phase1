"""Instrument a fresh 20 cm reference with one integral per doorway face."""
import sys,json
from pathlib import Path
from generate_cases import make_case

def prepare(dest,end):
    name,deck,meta=make_case(.2,100,end,name='vent_'+str(end))
    deck=deck.replace('&DUMP DT_DEVC=0.25','&DUMP DT_HRR=0.001, DT_DEVC=0.001')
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
    dest.mkdir()
    (dest/(name+'.fds')).write_text(deck.replace('&TAIL /','\n'.join(devices)+'\n&TAIL /'))
    (dest/'case.json').write_text(json.dumps(meta,indent=2))

if __name__=='__main__':
    prepare(Path(sys.argv[1]),int(sys.argv[2]))
