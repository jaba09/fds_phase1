"""Coarsen center-slice FDS temperatures to common 20 cm blocks."""
import csv,struct,json
from pathlib import Path
from plume_profile import record
from layer_analysis import read_model,root


def slice_grid(folder):
    h=json.loads((folder/'case.json').read_text())['dx_m']
    bins=round(.2/h)
    with next(folder.glob('*_1_1.sf')).open('rb') as f:
        label,_,unit=[record(f).strip() for _ in range(3)]
        i,n,j,j2,k,m=struct.unpack('<6i',record(f))
        if (label,unit,i,k,j2-j,n,m)!=(b'TEMPERATURE',b'C',0,0,0,30*bins,16*bins):
            raise ValueError('Unexpected slice')
        frames=[]
        while (raw:=record(f)):
            t,=struct.unpack('<f',raw)
            field=struct.unpack(f'<{(n+1)*(m+1)}f',record(f))
            if 90<=t<=120:
                frames.append(field)
    if len(frames)!=31:
        raise ValueError('Incomplete time series')
    def avg(x,z):
        indices=[(n+1)*(z*bins+k+1)+(4+x)*bins+i+1 for i in range(bins) for k in range(bins)]
        return sum(frame[p] for frame in frames for p in indices)/(31*bins*bins)
    return [[avg(x,z) for x in range(18)] for z in range(12)]


def main():
    model=read_model(root/'baseline/layers.csv')
    cases={'model':[[sum(r[f'x{x}'][90:121])/31 for x in range(18)] for r in model]}
    for i,dx in enumerate([20,10,5],1):
        cases[f'fds{dx}']=slice_grid(next(Path(f'runs/idle0{i}').glob('iso*')))
    cases['extended']=slice_grid(Path('results/phase3/extended'))
    with (root/'center_slice.csv').open('x') as out:
        w=csv.writer(out)
        w.writerow(['case','z_m','center_plane_mean_C','peak_x_m','peak_C',*[f'x{x}' for x in range(18)]])
        for case,grid in cases.items():
            for z,line in enumerate(grid):
                w.writerow([case,(2*z+1)/10,sum(line)/18,(2*line.index(max(line))+1)/10,max(line),*line])


if __name__=='__main__':
    main()
