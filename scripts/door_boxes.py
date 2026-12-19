from analyze import read,integral
from pathlib import Path
import sys
d,_=read(next(Path(sys.argv[1]).glob('*_devc.csv')))
for label in ['room','core']:
    t=d['Time']
    m=d['inventory_'+label]
    fluxes={axis+str(side):integral(t,d[f'{label}_{axis}{side}'])*(2*side-1) for axis in 'XYZ' for side in (0,1)}
    print(label,fluxes,'delta',m[-1]-m[0],'residual',m[-1]-m[0]+sum(fluxes.values()))
