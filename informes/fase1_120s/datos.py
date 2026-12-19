from pathlib import Path
import csv,bisect
out=Path(__file__).parent
def read(n):
    with next((out.resolve().parents[1]/f'runs/idle0{n}').glob('*/*devc.csv')).open() as f:
        rows=csv.reader(f)
        next(rows)
        header=next(rows)
        data=[list(map(float,row)) for row in rows if len(row)==len(header)]
    ts=[r[0] for r in data]
    def at(t,k):
        i=max(1,bisect.bisect_left(ts,t))
        a,b=data[i-1:i+1]
        return a[k]+(b[k]-a[k])*(t-a[0])/(b[0]-a[0])
    def mean(k):
        t=[90]+[x for x in ts if 90<x<120]+[120]
        return sum((b-a)*(at(a,k)+at(b,k))/2 for a,b in zip(t,t[1:]))/30
    print(n,[(header[k],round(mean(k),3)) for k in [12,2,10,11]],at(120,12))
    return [at(i/4,12) for i in range(481)]
with (out/'temperaturas.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['t_s','20cm_C','10cm_C','5cm_C'])
    for i,vals in enumerate(zip(*map(read,[1,2,3]))):w.writerow([i/4,*vals])
