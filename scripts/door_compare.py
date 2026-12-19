"""Combine complete 10 s FDS pilot balances with matching prototype windows."""
import csv,json,sys
from pathlib import Path
from door_budget import budget

w=csv.writer(sys.stdout)
w.writerow(['case','mean_in_kg_s','mean_out_kg_s','net_kg_s','net_kW','mass_loss_kg','residual_kg','T_room_end_C'])
for name in ['pilot','total','planes','boxes','tight','strict']:
    d=Path('results/phase3')/name
    r=budget(d)
    if not r['face_sums_pass']:
        raise ValueError(name)
    a=json.loads((d/'audit.json').read_text())
    w.writerow([name,*[r['full'][k] for k in ('m_in','m_out','m_net','h_net')],
                r['initial_kg']-r['final_kg'],r['mass_residual_kg'],a['final_room_C']])
for name in ['probe','mix','reservoir']:
    with open(Path('results/phase2')/name/'room.csv') as f:
        next(f)
        rows=csv.DictReader(f)
        start=next(rows)
        x=next(row for row in rows if float(row['Time'])==10)
        loss=float(start['mass'])-float(x['mass'])
        net=float(x['net_export_kg'])
        w.writerow([name,float(x['in_kg'])/10,float(x['out_kg'])/10,net/10,
                    float(x['export_J'])/10000,loss,net-loss,x['T_room_mean']])
