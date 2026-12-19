"""Square core and surrounding ring, positive upward and radially outward."""
import csv
from pathlib import Path
from column_audit import audit


def balance(inner,outer):
    # A tuple is (lower face, upper face, outward sides, inventory change).
    bi,ti,si,di=inner
    bo,to,so,do=outer
    terms=(bo-bi,to-ti,si,so,do-di)
    bottom,top,enter,leave,stored=terms
    return (*terms,bottom-top+enter-leave-stored)


def analyze(folder,dt):
    audit(folder,dt)
    with (folder/'column.csv').open() as f:
        rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
    n=round(1/dt)
    output=[]
    for unit,flux,inventory,scale,tol in [('kg/s','top','mass',1.,1e-10),
                                         ('kW','topJ','energy',.001,1e-7)]:
        for k in (10,11):
            def column(a,b,r):
                def diff(name,j=k):
                    i=12*r+j
                    return scale*(rows[24*b+i][name]-rows[24*a+i][name])
                side=-diff('sideJ') if flux=='topJ' else diff('outward')-diff('inward')
                return diff(flux,k-1),diff(flux),side,diff(inventory)
            for s in range(3):
                peak=0.
                for i in range(s*n,(s+1)*n):
                    core=column(i,i+1,0)
                    full=column(i,i+1,1)
                    if k==11 and (core[1] or full[1]):
                        raise ValueError('Ceiling leak')
                    peak=max(peak,abs(balance(core,full)[-1]))
                inner=column(s*n,(s+1)*n,0)
                outer=column(s*n,(s+1)*n,1)
                ring=balance(inner,outer)
                if peak>tol or abs(ring[-1])>tol:
                    raise ValueError('Ring balance')
                output.append(dict(dt_ms=round(dt*1000),start_s=s,end_s=s+1,
                    floor_m=k/5,unit=unit,core_bottom=inner[0],core_top=inner[1],
                    core_storage=inner[3],ring_bottom=ring[0],ring_top=ring[1],
                    inner_out=ring[2],outer_out=ring[3],ring_storage=ring[4],
                    ring_residual=ring[5],peak_step_residual_SI=peak/scale))
    return output


if __name__=='__main__':
    data=[]
    for case,dt in [('base',.01),('half',.005)]:
        data.extend(analyze(Path('results/phase9')/case,dt))
    with open('results/phase10/ceiling.csv','x') as stream:
        writer=csv.DictWriter(stream,fieldnames=data[0])
        writer.writeheader()
        writer.writerows(data)
