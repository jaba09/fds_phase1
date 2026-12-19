"""Positive x points out of the room. Integrate preceding-bin mean rates."""
import sys,json
from pathlib import Path
from analyze import read,integral,audit

def budget(folder):
    meta=json.loads((folder/'case.json').read_text())
    check,d,u=audit(folder)
    t=d['Time']
    if u['room_mass']!='kg' or not check['passed']:
        raise ValueError('Run or unit check failed')
    q={}
    diagnostics={}
    for stem,unit in [('m','kg/s'),('h','kW')]:
        keys=[f'{stem}_{z}_{y}' for z in range(10) for y in range(4)]
        if not all(u[k]==unit for k in keys+[stem+'_net']):
            raise ValueError(unit)
        faces=list(zip(*(d[k] for k in keys)))
        error=max(abs(sum(row)-net) for row,net in zip(faces,d[stem+'_net']))
        diagnostics[stem+'_face_sum_max_abs']=error
        q[stem+'_net']=d[stem+'_net']
        if stem=='m':
            mass=faces
        q[stem+'_out']=[sum(v for v,m in zip(row,mr) if m>=0) for row,mr in zip(faces,mass)]
        q[stem+'_in']=[a-b for a,b in zip(q[stem+'_out'],map(sum,faces))]
    end=meta['duration_s']
    def window(a,b):
        def avg(v):
            return sum(max(0,min(r,b)-max(l,a))*x for l,r,x in zip(t,t[1:],v[1:]))/(b-a)
        return {k:avg(v) for k,v in q.items()}
    diagnostics.update(full=window(0,end),mass_residual_kg=d['room_mass'][-1]-d['room_mass'][0]+integral(t,q['m_net']),
                       initial_kg=d['room_mass'][0],final_kg=d['room_mass'][-1],steps=len(t)-1)
    if end>=120:
        diagnostics['last30']=window(90,120)
    diagnostics['face_sums_pass']=diagnostics['m_face_sum_max_abs']<1e-5 and diagnostics['h_face_sum_max_abs']<1e-3
    return diagnostics

if __name__=='__main__':
    report=budget(Path(sys.argv[1]))
    print(json.dumps(report,indent=2))
    sys.exit(int(not report['face_sums_pass']))
