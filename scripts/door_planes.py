from analyze import read,integral
from pathlib import Path
import sys
d,_=read(next(Path(sys.argv[1]).glob('*_devc.csv')))
for label in ['inner','wall','outer']:
    t=d['Time']
    m=d['mass_'+label]
    q=d['flow_'+label]
    print(label, 'initial',m[0],'final',m[-1],'integral',integral(t,q),'residual',m[-1]-m[0]+integral(t,q))
