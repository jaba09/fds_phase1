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

// next holds updated densities and reconstructed velocities on entry.
// The final cell is reserved for ambient gas with zero incoming momentum.
inline void advect(const Cells& q, Cells& next, Faces& faces,double dt,double h){
    const int N=int(q.size())-1;
    // Advect reconstructed velocity using the same mass flux.
    auto velocity=next;
    for(int i=0;i<N;i++) for(int d=1;d<=3;d++) next[i][d]*=q[i][0];
    for(auto f:faces){
        int up=f.u>=0?f.i:f.j;
        for(int d=1;d<=3;d++){
            double change=up==N?0:flux(dt,h,f,q[up][0])*velocity[up][d];
            next[f.i][d]-=change;
            if(f.j<N) next[f.j][d]+=change;
        }
    }
    for(int i=0;i<N;i++) if(!(next[i][0]>0)) throw std::runtime_error("invalid density");
    // Interpolate changes only, avoiding repeated smoothing of the face field.
    for(auto& f:faces){
        int d=f.d+1;
        auto delta=[&](int i){return next[i][d]/next[i][0]-velocity[i][d];};
        f.u+=f.j==N?delta(f.i):.5*(delta(f.i)+delta(f.j));
    }
}
}
