#include "../scripts/transport.hpp"
#include <cmath>
#include <iostream>

using namespace transport;

void check(double actual,double expected){
    if(!(std::abs(actual-expected)<1e-12)) throw std::runtime_error("transport mode mismatch");
}

int main(){
    // Two cells and the reserved exterior. Zero reconstructed velocity
    // isolates the face residual without advective momentum.
    Cells q(3);
    q[0][0]=q[1][0]=q[2][0]=1;
    Faces faces{{0,1,0,1.},{1,2,0,.4}};
    auto next=q;
    advect(q,next,faces,.01,.2,0,false,false,true);
    check(faces[0].u,.99);
    check(faces[1].u,.4);
    // Velocity jump tangential to a single face at rest.
    for(int dir:{0,2}){
        Faces axis{{0,1,dir,0}};
        next=q;
        next[0][2]=1;
        advect(q,next,axis,.01,.2,.0025,false,true,false);
        check(next[1][2],dir==2?.0025:0.);
        check(next[0][2]+next[1][2],1.);
    }
    for(int dir:{0,1,2}){
        Faces axis{{0,1,dir,0}};
        next=q;
        int tangential=1+(dir+1)%3;
        next[0][tangential]=1;
        advect(q,next,axis,.01,.2,.0025,false,false,false,true);
        check(next[1][tangential],dir==2?0.:.0025);
        check(next[0][tangential]+next[1][tangential],1.);
    }
    std::cout<<"Face damping, unchanged outlet, directional momentum and conservation passed.\n";
}
