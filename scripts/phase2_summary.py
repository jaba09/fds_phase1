import csv,sys
from pathlib import Path
from phase2 import mean,read

for name in sys.argv[1:]:
    d=Path('results/phase2')/name
    data,_=read(d/'room.csv')
    t=data['Time']
    def avg(key):
        return mean(t,data[key],90,120,False)
    print(name, {k:round(avg(k),4) for k in ('T_room_mean','T_center_z2.2','U_door_z1','cell09','cell11','face09','face11','axis21','axis23') if k in data})
    if 'slice_0' in data:
        print('peak C, x',max((sum(data[f'slice_{x}'][t.index(i)] for i in range(90,121))/31,.2*x+.1) for x in range(18)))
    print('final',[(k,data[k][-1]) for k in ('in_kg','out_kg','storage_J','export_J') if k in data])
    print('5cm RMS',[(r['probe'],round(float(r['rmse']),3)) for r in csv.DictReader(open(d/'errors.csv')) if r['grid_cm']=='5' and r['probe'] in ('T_room_mean','U_door_z1','T_center_z2.2')])
