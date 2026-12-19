"""Screen one-factor prototype variants against the same archived FDS cases."""
import csv,math,sys
from pathlib import Path
from layer_analysis import analyze,read_model,fds_input,root,model_values,heater

def summarize(name,d,base=Path('results/phase5')):
    case=root/'baseline' if name=='baseline' else base/name
    if not (case/'run.log').read_text().endswith('completed\n'):
        raise RuntimeError(name)
    model=read_model(case/'layers.csv')
    peak=0
    for a in range(120):
        low=heater(a+1)-heater(a)
        for row in model:
            _,_,door,up,store,_=model_values(row,a,a+1)
            peak=max(peak,abs(low-door-up-store))
            low=up
    if peak>1e-6:
        raise ValueError('layer budget')
    rows,summary=analyze(model,d)
    sel=[r for r in rows if r['start']==90]
    model_rows,ref=sel[:12],sel[12:]
    def rms(key,n):
        return math.sqrt(sum((a[key]-b[key])**2 for a,b in zip(model_rows[:n],ref[:n]))/n)
    stats=next(r for r in summary if r['start']==90 and r['case']=='baseline')
    stats.update(case=name,peak_balance_kW=peak,T_profile_rmse=rms('temp_C',12),
                 mass_profile_rmse=rms('door_kg_s',10),heat_profile_rmse=rms('door_kW',10),
                 top_share=model_rows[9]['door_kW']/stats['door_kW'])
    flow=[r['door_kg_s'] for r in model_rows[:10]]
    stats['sign_changes']=sum(x*y<0 for x,y in zip(flow,flow[1:]))
    errors=Path('results/phase2/probe') if name=='baseline' else case
    with (errors/'errors.csv').open() as f:
        for r in csv.DictReader(f):
            if r['grid_cm']=='5' and r['probe'] in ['T_room_mean','T_center_z2.2','U_door_z1']:
                stats['rmse120_'+r['probe']]=float(r['rmse'])
    for r in model_rows:
        r['case']=name
    return stats,model_rows,ref

if __name__=='__main__':
    d,_=fds_input(root/'fds20')
    profiles=[]
    summaries=[]
    for name in sys.argv[1:]:
        stats,rows,ref=summarize(name,d)
        summaries.append(stats)
        profiles.extend(rows)
    for filename,records in [('summary.csv',summaries),('profiles.csv',profiles+ref)]:
        with (Path('results/phase5')/filename).open('x') as out:
            w=csv.DictWriter(out,fieldnames=records[0])
            w.writeheader()
            w.writerows(records)

