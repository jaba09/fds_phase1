"""Matched horizontal temperature spread and resolved exchange at slab interfaces."""
import csv,math
from statistics import median
from pathlib import Path
from trial_compare import summarize
from layer_analysis import read_model,root,fds_input

out=Path('results/phase6')

def profile(name,z,x):
    peak=max(x)
    def width(bg):
        return .2*sum(max(0,v-bg) for v in x)/(peak-bg) if peak>bg else None
    return dict(case=name,z=z,peak_C=peak,peak_x=(x.index(peak)+.5)*.2,
                median_C=median(x),width_m=width(median(x)),width_min_bg_m=width(min(x)))

def circulation(name,layers):
    with (out/name/'circulation.csv').open() as f:
        samples={(int(r['t']),int(r['k'])):r for r in csv.DictReader(f)}
    if len(samples)!=121*11:
        raise ValueError('incomplete samples')
    rows=[]
    for k in range(11):
        def rate(key):
            return (float(samples[120,k][key])-float(samples[90,k][key]))/30
        def slab(j,key):
            return (layers[j][key][120]-layers[j][key][90])/30
        m=rate('rise_kg')-rate('fall_kg')+sum(slab(j,'mass_kg')+slab(j,'door_kg') for j in range(k+1))
        e=rate('rise_J')-rate('fall_J')-slab(k,'up_J')
        if abs(m)>1e-8 or abs(e)>1e-3:
            raise ValueError((k,m,e))
        rows.append(dict(case=name,height_m=(k+1)/5,up_kg_s=rate('rise_kg'),down_kg_s=rate('fall_kg'),
                         up_kW=rate('rise_J')/1000,down_kW=rate('fall_J')/1000,
                         mass_residual_kg_s=m,energy_residual_W=e))
    return rows

def write(name,rows):
    with (out/name).open('x') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)

def main():
    profiles=[]
    with (root/'center_slice.csv').open() as f:
        for r in csv.DictReader(f):
            if r['case']!='model':
                profiles.append(profile(r['case'],float(r['z_m']),[float(r[f'x{i}']) for i in range(18)]))
    d,_=fds_input(root/'fds20')
    stats,flow,slabs=[],[],[]
    for name in ['control','lateral']:
        row,block,ref=summarize(name,d,out)
        stats.append(row)
        slabs.extend(block)
        layers=read_model(out/name/'layers.csv')
        flow.extend(circulation(name,layers))
        for k,r in enumerate(layers):
            profiles.append(profile(name,(2*k+1)/10,[sum(r[f'x{i}'][90:])/31 for i in range(18)]))
    write('profiles.csv',slabs+ref)
    write('summary.csv',stats)
    write('spread.csv',profiles)
    write('exchange.csv',flow)

if __name__=='__main__':
    main()
