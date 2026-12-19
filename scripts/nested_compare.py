"""Cross-check pilot devices against the archived trajectory and HRR totals."""
import json
from pathlib import Path
from analyze import read, integral
from nested_energy import analyze, openings

p=Path('results/phase8/pilot')
d,_=read(p/'vent_10_devc.csv')
ref,_=read(Path('results/phase4/fds20/vent_120_devc.csv'))
n=0
for a,b in zip(d['Time'],ref['Time']):
    if a!=b:
        break
    n+=1
if not n or d['Time'][-1]!=10:
    raise ValueError('Check pilot coverage')
changed=[k for k in ref if ref[k][:n]!=d[k][:n]]
rows,gross=analyze(d)
q=rows[1]
hr,_=read(p/'vent_10_hrr.csv')
def rate(k):
    return integral(d['Time'],d[k])
def global_rate(k):
    return integral(hr['Time'],hr[k])
href=d['cv_hroom'][0]/d['cv_mroom'][0]
raw=d['cv_hwhole'][-1]-d['cv_hwhole'][0]
corrected_export=-global_rate('Q_CONV')-href*rows[0]['outer']
if abs(global_rate('Q_ENTH')-raw)>.001:
    raise ValueError('Raw storage mismatch')
print(json.dumps(dict(ambient_kJ_kg=href,raw_storage_kJ=raw,
    HRR_minus_raw_kJ=global_rate('Q_ENTH')-raw,
    adjusted_global_export_kJ=corrected_export,
    adjusted_minus_outer_kJ=corrected_export-q['outer'],
    shared_devices=len(ref)-1,matching_times=n,last_shared_s=d['Time'][n-1],
    changed=changed,samples=len(d['Time']),outer_faces={
    k:[sign*rate('cv_m'+k),sign*rate('cv_h'+k)] for k in openings if k!='exit'
    for sign in [1 if k.endswith('1') else -1]},
    passage_plus_exterior_kJ=q['passage']+q['exterior'],
    domain_minus_measured_storage_kJ=global_rate('Q_ENTH')-q['whole'],
    domain_minus_measured_export_kJ=-global_rate('Q_CONV')-q['outer'],
    exit_minus_full_wall_kg=rate('cv_mexit')-rate('flow_outer'),
    max_room_mass_error_kg=max(abs(x-y) for x,y in zip(d['room_mass'],d['cv_mroom']))),indent=2))
