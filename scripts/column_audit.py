"""Per-step balances for two fixed columns. SI units."""
import csv,math,sys
from pathlib import Path


def source(t):
    return 100000*(t*t/2 if t<1 else t-.5)


def audit(folder,dt):
    with (folder/'column.csv').open() as f:
        rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
    n=round(3/dt)
    if len(rows)!=24*(n+1):
        raise ValueError('incomplete')
    worst_m=worst_e=0
    for i,b in enumerate(rows):
        step,offset=divmod(i,24)
        r,k=divmod(offset,12)
        if (not all(map(math.isfinite,b.values())) or b['r']!=r+2 or b['k']!=k
                or abs(b['t']-step*dt)>1e-10):
            raise ValueError(i)
        if not step:
            if abs(b['mass']-1.204*.008*(2*b['r'])**2)>1e-12 or any(
                    b[x] for x in ('energy','top','topJ','sideJ','inward','outward')):
                raise ValueError('initial state')
            continue
        def delta(name,j=i):
            return rows[j][name]-rows[j-24][name]
        m=delta('inward')-delta('outward')-delta('top')-delta('mass')
        e=delta('sideJ')-delta('topJ')-delta('energy')
        if k:
            m+=delta('top',i-1)
            e+=delta('topJ',i-1)
        else:
            e+=source(step*dt)-source((step-1)*dt)
        worst_m=max(worst_m,abs(m))
        worst_e=max(worst_e,abs(e))
    print('steps, peak residual kg, J',n,worst_m,worst_e)
    if worst_m>1e-10 or worst_e>1e-4:
        raise ValueError('local conservation')
    def profiles():
        for r in (2,3):
            for t in (1,2,3):
                start=24*round((t-1)/dt)+12*(r-2)
                stop=24*round(t/dt)+12*(r-2)
                def change(key,k):
                    return rows[stop+k][key]-rows[start+k][key]
                for k in range(12):
                    def below(key):
                        return sum(change(key,j) for j in range(k+1))
                    yield dict(width_m=round(.4*r,1),end_s=t,z_m=round(.2*(k+1),1),
                               net_up_kg_s=change('top',k),net_up_kW=change('topJ',k)/1000,
                               side_in_kg_s=below('inward'),side_out_kg_s=below('outward'),
                               net_side_kg_s=below('inward')-below('outward'),
                               storage_kg_s=below('mass'),side_kW=below('sideJ')/1000,
                               storage_kW=below('energy')/1000)
    return list(profiles())


if __name__=='__main__':
    folder=Path(sys.argv[1])
    rows=audit(folder,float(sys.argv[2]))
    with (folder/'profiles.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
