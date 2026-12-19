#pragma once
#include "pressure.hpp"
#include <array>
#include <vector>

namespace transport {
using State=std::array<double,6>; // density, momentum xyz, soot and CO partial densities
using Cells=std::vector<State>;
using Faces=std::vector<pressure::Face>;

inline double flux(double dt,double h,const pressure::Face& f,double density){
    return dt/h*f.u*density;
}

// Exchange a volume fraction across each interior face. Exterior exchange
// is advective only. Return the signed outgoing inventory per cell volume.
inline double scalar_change(const Cells& q,const pressure::Face& f,int k,
                            double dt,double h,double mix){
    int up=f.u>=0?f.i:f.j;
    double change=flux(dt,h,f,q[up][k]);
    if(f.j!=int(q.size())-1) change+=mix*(q[f.i][k]-q[f.j][k]);
    return change;
}

// next holds updated densities and reconstructed velocities on entry.
// The final cell is reserved for ambient gas with zero incoming momentum.
inline void advect(const Cells& q, Cells& next, Faces& faces,double dt,double h,double mix=0,bool inlet=false,
                   bool vertical=false,bool filter=false,bool lateral=false){
    const int N=int(q.size())-1;
    // Advect reconstructed velocity using the same mass flux.
    auto velocity=next;
    for(int i=0;i<N;i++) for(int d=1;d<=3;d++) next[i][d]*=q[i][0];
    for(auto f:faces){
        int up=f.u>=0?f.i:f.j;
        for(int d=1;d<=3;d++){
            double donor=up==N?(inlet && d==f.d+1?f.u:0.):velocity[up][d];
            double change=flux(dt,h,f,q[up][0])*donor;
            if(mix && f.j<N && (!vertical || f.d==2) && (!lateral || f.d!=2)) change+=mix*(q[f.i][0]*velocity[f.i][d]-q[f.j][0]*velocity[f.j][d]);
            next[f.i][d]-=change;
            if(f.j<N) next[f.j][d]+=change;
        }
    }
    for(int i=0;i<N;i++) if(!(next[i][0]>0)) throw std::runtime_error("invalid density");
    // Interpolate changes only, avoiding repeated smoothing of the face field.
    for(auto& f:faces){
        int d=f.d+1;
        auto delta=[&](int i){return next[i][d]/next[i][0]-velocity[i][d];};
        // Relax only the interior face component lost in reconstruction.
        // Set the smooth-mode diffusivity to 0.01 m²/s for this trial.
        if(filter && f.j<N){
            double weight=4*.01*dt/(h*h);
            if(weight>1) throw std::runtime_error("face relaxation");
            f.u+=weight*(.5*(velocity[f.i][d]+velocity[f.j][d])-f.u);
        }
        f.u+=f.j==N?delta(f.i):.5*(delta(f.i)+delta(f.j));
    }
}
}
