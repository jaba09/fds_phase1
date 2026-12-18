#!/usr/bin/env python3
"""3D constant-density periodic finite-volume upwind advection verification.
Not a buoyancy solver. Standard library only.
"""
import math,json,argparse
from pathlib import Path
def run(n, duration=0.5):
    dx=1/n; u=(.5,.25,-.125); dt0=.45*dx/sum(map(abs,u))
    nt=math.ceil(duration/dt0);dt=duration/nt;c=[v*dt/dx for v in u]
    def profile(x,y,z):
        return .5+.2*math.cos(2*math.pi*x)*math.cos(2*math.pi*y)*math.cos(2*math.pi*z)
    def ind(i,j,k):return ((i%n)*n+j%n)*n+k%n
    coords=[(i,j,k) for i in range(n) for j in range(n) for k in range(n)]
    a=[profile((i+.5)*dx,(j+.5)*dx,(k+.5)*dx) for i,j,k in coords]
    mass0=math.fsum(a)*dx**3
    neighbors=[]
    for i,j,k in coords:
        neighbors.append((ind(i-1,j,k),ind(i,j-1,k),ind(i,j,k+1)))
    for _ in range(nt):
        a=[v+sum(abs(w)*(a[neighbor]-v) for w,neighbor in zip(c,nb)) for v,nb in zip(a,neighbors)]
    exact=[profile((i+.5)*dx-u[0]*duration,(j+.5)*dx-u[1]*duration,(k+.5)*dx-u[2]*duration) for i,j,k in coords]
    return dict(n=n,steps=nt,cfl=sum(map(abs,c)),mass_relative_error=abs(math.fsum(a)*dx**3/mass0-1),l1_error=math.fsum(abs(x-y) for x,y in zip(a,exact))*dx**3,min=min(a),max=max(a))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,default=Path('scalar_results.json'));a=p.parse_args()
    r=[run(n) for n in (8,16,32)]
    for i in range(1,len(r)):r[i]['observed_order']=math.log(r[i-1]['l1_error']/r[i]['l1_error'],2)
    assert all(x['mass_relative_error']<1e-12 and .3-1e-12<=x['min']<=x['max']<=.7+1e-12 for x in r)
    assert all(r[i]['l1_error']<r[i-1]['l1_error'] for i in range(1,len(r)))
    a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
