"""Last 30 seconds, cell-centered vertical temperature slice, x fastest."""
import csv,struct,json
from pathlib import Path


def record(f):
    b=f.read(4)
    if not b:
        return None
    n,=struct.unpack('<i',b)
    data=f.read(n)
    if f.read(4)!=b:
        raise ValueError('Fortran record mismatch')
    return data


def profile(folder):
    h=json.loads((folder/'case.json').read_text())['dx_m']
    rows=[]
    with next(folder.glob('*_1_1.sf')).open('rb') as f:
        label,_,unit=[record(f).strip() for i in range(3)]
        i,n,j,j2,k,m=struct.unpack('<6i',record(f))
        if (label,unit,i,k,j2-j)!=(b'TEMPERATURE',b'C',0,0,0):
            raise ValueError('Expected cell-centered xz temperature')
        while (raw:=record(f)):
            t,=struct.unpack('<f',raw)
            field=struct.unpack(f'<{(n+1)*(m+1)}f',record(f))
            if 90<=t<=120:
                rows.append(field)
    if not rows:
        raise ValueError('No slice data')
    for ix in range(round(.8/h)+1,round(4.4/h)+1):
        iz=[k for k in range(1,m+1) if 1.0<(k-.5)*h<1.2]
        yield [h,len(rows),(ix-.5)*h-.8,
               sum(row[(n+1)*k+ix] for row in rows for k in iz)/len(rows)/len(iz)]


if __name__=='__main__':
    with Path('results/phase2/b/slices.csv').open('x') as file:
        w=csv.writer(file)
        w.writerow(['dx','frames','x','mean_C'])
        for n in [1,2,3]:
            rows=list(profile(next(Path(f'runs/idle0{n}').glob('iso*'))))
            print(max(rows,key=lambda row:row[-1]))
            w.writerows(rows)
