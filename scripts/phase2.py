"""Compare interval-averaged FDS devices with instantaneous room histories."""
from pathlib import Path
from bisect import bisect_left
import csv,math,sys
from analyze import read,audit


def mean(t,x,a,b,interval):
    """FDS observations are preceding-bin means. Interpolate solver linearly."""
    if not t[0]<=a<b<=t[-1]:
        raise ValueError('incomplete history')
    total=0.
    for i in range(max(1,bisect_left(t,a)),bisect_left(t,b)+1):
        l,r=max(a,t[i-1]),min(b,t[i])
        if r<=l:
            continue
        value=x[i]
        if not interval:
            w=((l+r)/2-t[i-1])/(t[i]-t[i-1])
            value=x[i-1]+w*(x[i]-x[i-1])
        total+=value*(r-l)
    return total/(b-a)


def main(dest):
    if not (dest/'run.log').read_text().strip().endswith('completed'):
        raise ValueError('Run not confirmed complete')
    model,mu=read(dest/'room.csv')
    refs=[]
    for n in (1,2,3):
        report,data,units=audit(next(Path(f'runs/idle0{n}').glob('iso*')))
        if not report['passed']:
            raise ValueError('FDS audit failed')
        refs.append((data,units))
    fields=[k for k in model if k.startswith(('T_','U_'))]
    if len(fields)!=12:
        raise ValueError('Missing probes')
    with (dest/'profiles.csv').open('x') as output,(dest/'errors.csv').open('x') as metrics:
        w=csv.writer(output)
        e=csv.writer(metrics)
        w.writerow(['start','end','probe','unit','20cm','10cm','5cm','model','grid_range','model_minus_5cm','order'])
        e.writerow(['grid_cm','probe','unit','bias','mae','rmse'])
        for key in fields:
            for grid,(data,units) in zip((20,10,5),refs):
                if units[key]!=mu[key] or units['Time']!=mu['Time']:
                    raise ValueError(key)
                t=data['Time']
                errors=[(b-a,mean(model['Time'],model[key],a,b,False)-v)
                        for a,b,v in zip(t,t[1:],data[key][1:])]
                bias,mae,mse=[sum(dt*f(v) for dt,v in errors)/120
                              for f in (float,abs,lambda v:v*v)]
                e.writerow([grid,key,mu[key],bias,mae,math.sqrt(mse)])
            for a,b in [(0,30),(30,60),(60,90),(90,120),(60,120),(0,120)]:
                values=[mean(d['Time'],d[key],a,b,True) for d,u in refs]
                m=mean(model['Time'],model[key],a,b,False)
                x,y,z=values
                ratio=(x-y)/(y-z) if y!=z else 0
                order=math.log2(ratio) if ratio>1 else ''
                w.writerow([a,b,key,mu[key],*values,m,max(values)-min(values),m-z,order])


if __name__=='__main__':
    main(Path(sys.argv[1]))
