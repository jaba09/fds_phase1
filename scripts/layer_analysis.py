"""Phase 4 analysis, reported rates positive upward and outward."""
import csv,json,math,sys
from pathlib import Path
from phase2 import mean,read
from vent_windows import at

root=Path('results/phase4')
windows=[(0,30),(30,60),(60,90),(90,120),(0,120)]


def heater(t):
    return 100*(t*t/2 if t<1 else t-.5)


def read_model(path):
    with path.open() as stream:
        samples=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
    if len(samples)!=121*12 or any(row['t']!=i//12 or row['k']!=i%12 for i,row in enumerate(samples)):
        raise ValueError('Missing layer samples')
    return [{key:[s[key] for s in samples[k::12]] for key in samples[0]} for k in range(12)]


def fds_input(case):
    d,units=read(case/'vent_120_devc.csv')
    old,ou=read(Path('results/phase3/extended/vent_120_devc.csv'))
    changed=[key for key in old if old[key]!=d[key] or ou[key]!=units[key]]
    if changed:
        raise ValueError(f'Original devices changed: {changed}')
    for k in range(12):
        for key,unit in [('temp','C'),('mass','kg'),('energy','kJ'),('up','kW')]:
            if k==11 and key=='up':
                continue
            if units[f'layer_{key}_{k}']!=unit:
                raise ValueError('Unexpected layer units')
    residuals={}
    for key,ref,scale in [('temp','T_room_mean',12),('mass','room_mass',1)]:
        residuals[key]=max(abs(sum(group)/scale-value) for group,value in
                           zip(zip(*(d[f'layer_{key}_{k}'] for k in range(12))),d[ref]))
    if residuals['temp']>1e-4 or residuals['mass']>1e-5:
        raise ValueError(residuals)
    return d,dict(shared_columns=len(old),samples=len(d['Time']),max_layer_sum_errors=residuals)


def model_values(row,a,b):
    def rate(k):
        return (row[k][b]-row[k][a])/(b-a)
    return (mean(row['t'],row['room_C'],a,b,False),rate('door_kg'),rate('door_J')/1000,
            rate('up_J')/1000,rate('stored_J')/1000,row['stored_J'][b]/1000)


def fds_values(d,k,a,b):
    t=d['Time']
    def avg(v):
        return mean(t,v,a,b,True)
    def energy(x):
        # Remove the ambient specific enthalpy at the current mass, not
        # the initial extensive energy, since this is an open system.
        m=d[f'layer_mass_{k}']
        e=d[f'layer_energy_{k}']
        return at(t,e,x)-at(t,m,x)*e[0]/m[0]
    def flux(stem):
        return sum(avg(d[f'{stem}_{k}_{j}']) for j in range(4)) if k<10 else 0.
    return (avg(d[f'layer_temp_{k}']),flux('m'),flux('h'),
            avg(d[f'layer_up_{k}']) if k<11 else 0.,(energy(b)-energy(a))/(b-a),energy(b))


def analyze(model,d):
    rows=[]
    summary=[]
    for a,b in windows:
        for name in ('baseline','FDS'):
            low=0.
            block=[]
            for k in range(12):
                temp,m,q,up,store,energy=(model_values(model[k],a,b) if name=='baseline'
                                         else fds_values(d,k,a,b))
                source=(heater(b)-heater(a))/(b-a) if k==0 else 0.
                residual=source+low-up-q-store
                if name=='baseline' and abs(residual)>1e-6:
                    raise ValueError(f'Layer heat budget {a}, {k}, {residual}')
                rec=dict(case=name,start=a,end=b,z_m=(2*k+1)/10,temp_C=temp,
                         door_kg_s=m,door_kW=q,up_kW=up,storage_kW=store,
                         inventory_kJ=energy,residual_kW=residual)
                block.append(rec)
                low=up
            rows.extend(block)
            def total(key):
                return math.fsum(r[key] for r in block)
            lower=math.fsum(r['temp_C'] for r in block[:6])/6
            upper=math.fsum(r['temp_C'] for r in block[6:])/6
            summary.append(dict(case=name,start=a,end=b,lower_C=lower,upper_C=upper,
                                contrast_K=upper-lower,room_C=(upper+lower)/2,
                                up_at_1p2_kW=block[5]['up_kW'],door_kW=total('door_kW'),
                                storage_kW=total('storage_kW'),inventory_kJ=total('inventory_kJ'),
                                residual_kW=total('residual_kW')))
    return rows,summary


if __name__=='__main__':
    case=root/'fds20'
    if not (case/'run.log').read_text().endswith('completed\n'):
        raise ValueError('FDS pending')
    if not json.loads((case/'audit.json').read_text())['passed']:
        raise ValueError('Heat audit failed')
    d,checks=fds_input(case)
    rows,summary=analyze(read_model(root/'baseline/layers.csv'),d)
    dest=root/sys.argv[1]
    dest.mkdir()
    for name,records in [('profiles',rows),('summary',summary)]:
        with (dest/(name+'.csv')).open('x') as stream:
            w=csv.DictWriter(stream,fieldnames=records[0])
            w.writeheader()
            w.writerows(records)
    (dest/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
