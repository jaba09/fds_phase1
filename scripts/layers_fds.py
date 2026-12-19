"""Append 12 horizontal layer inventories to the extended doorway case."""
from pathlib import Path
import sys
from door_fds import prepare

dest=Path(sys.argv[1])
prepare(dest,120,'extended')
p=dest/'vent_120.fds'
original=Path('results/phase3/extended/vent_120.fds').read_text()
if original!=p.read_text():
    raise ValueError('Phase 3 deck changed')
devices=[]
for k in range(12):
    a,b=k/5,(k+1)/5
    for key,q,stat in [('temp','TEMPERATURE','VOLUME MEAN'),('mass','DENSITY','VOLUME INTEGRAL'),
                       ('energy','SENSIBLE ENTHALPY','VOLUME INTEGRAL')]:
        devices.append(f"&DEVC ID='layer_{key}_{k}', XB=0,3.6,0,2.4,{a:g},{b:g}, QUANTITY='{q}', SPATIAL_STATISTIC='{stat}' /")
    if k<11:
        devices.append(f"&DEVC ID='layer_up_{k}', XB=0,3.6,0,2.4,{b:g},{b:g}, QUANTITY='ENTHALPY FLUX Z', SPATIAL_STATISTIC='AREA INTEGRAL' /")
p.write_text(original.replace('&TAIL /','\n'.join(devices)+'\n&TAIL /'))
