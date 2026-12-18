#!/usr/bin/env python3
"""Extract device histories and run metadata; does not parse 3D/slice binary fields."""
from pathlib import Path
import argparse,csv,json
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',type=Path);a=p.parse_args()
    case=a.case; meta=json.loads((case/'case.json').read_text()); f=case/(meta['chid']+'_devc.csv')
    with f.open(newline='') as stream: rows=list(csv.reader(stream))
    if len(rows)<3: raise SystemExit('Missing FDS device data')
    units,header=rows[:2]; data=[]
    for row in rows[2:]:
        if not row or not any(x.strip() for x in row): continue
        if len(row)!=len(header): raise ValueError('unexpected column count')
        data.append([float(x) for x in row])
    if not data: raise SystemExit('No samples')
    info={'case':meta,'samples':len(data),'final_time_s':data[-1][0],'devices':{}}
    for i,name in enumerate(header[1:],1):
        col=[r[i] for r in data];info['devices'][name.strip()]={'units':units[i].strip(),'min':min(col),'max':max(col),'final':col[-1]}
    if (case/'run_status.json').exists():info['run']=json.loads((case/'run_status.json').read_text())
    outfile=case/'summary.json';outfile.write_text(json.dumps(info,indent=2)+'\n');print(outfile)
if __name__=='__main__':main()
