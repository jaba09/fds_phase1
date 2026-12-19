"""Last 30 s diagnostics for layer and vent organization."""
import csv,json,sys
from pathlib import Path


def measures(rows):
    if len(rows)!=12:
        raise ValueError('Expected 12 complete slabs')
    def column(key):
        return [float(r[key]) for r in rows]
    z=column('z_m')
    m=column('door_kg_s')
    q=column('door_kW')
    e=column('inventory_kJ')
    t=column('temp_C')
    def weighted_height(values):
        return sum(a*max(0,b) for a,b in zip(z,values))/sum(max(0,b) for b in values)
    crossings=[x+.2*(-a)/(b-a) for x,a,b in zip(z,m,m[1:]) if a*b<0]
    return dict(flow_sign_interpolations_m=crossings,positive_strip_heat_centroid_m=weighted_height(q),
                positive_strip_mass_centroid_m=weighted_height(m),
                top_strip_net_heat_share=q[9]/sum(q),upper_half_inventory_kJ=sum(e[6:]),
                lower_half_inventory_kJ=sum(e[:6]),upper_quarter_C=sum(t[-3:])/3,
                lower_quarter_C=sum(t[:3])/3,
                largest_layer_energy_residual_kW=max(map(abs,column('residual_kW'))))


if __name__=='__main__':
    dest=Path(sys.argv[1])
    with (dest/'profiles.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['start']=='90']
    report={k:measures([r for r in rows if r['case']==k]) for k in ('FDS','baseline')}
    with (dest/'differences.json').open('x') as out:
        json.dump(report,out,indent=2)
