// One pressure projection followed by an isolated advection budget.
#include "../scripts/room_grid.hpp"
#include "../scripts/transport.hpp"
#include <cmath>
#include <iomanip>
#include <iostream>
#include <set>

using namespace room_grid;
using namespace transport;
using pressure::Field;

void check(bool ok,const char* message){
    if(!ok) throw std::runtime_error(message);
}

int main(){
    constexpr double dt=.01, area=h*h, volume=h*area, ambient=1.204;
    auto faces=make_faces();
    Cells q(N+1),next(N+1);
    Field p(N+1),rhs(N+1),div(N+1);
    std::set<int> door;
    q[N][0]=ambient;
    for(int i=0;i<N;i++){
        q[i][0]=1.10-.02*(i/216);
        next[i][0]=q[i][0];
    }
    for(auto& f:faces){
        if(f.j==N){
            double x=(f.i%18+1)*h,y=(f.i/18%12+.5)*h,z=(f.i/216+.5)*h;
            check(f.d==0 && std::abs(x-3.6)<1e-12 && y>.8 && y<1.6 && z<2,
                  "unexpected opening");
            check(door.insert(f.i).second,"duplicate opening");
        }
        double rho=.5*(q[f.i][0]+q[f.j][0]);
        f.b=pressure::coefficient(dt,h,rho,f.j==N);
        if(f.d==2) f.u=dt*9.81*(ambient/rho-1);
        rhs[f.i]-=f.u;
        rhs[f.j]+=f.u;
    }
    check(door.size()==40,"door area");
    rhs[N]=0;
    pressure::solve(faces,p,rhs);
    double in=0,out=0,massIn=0,massOut=0;
    for(auto& f:faces){
        f.u+=f.b*(p[f.i]-p[f.j]);
        check(std::isfinite(f.u),"nonfinite velocity");
        div[f.i]+=f.u/h;
        div[f.j]-=f.u/h;
        next[f.i][1+f.d]+=.5*f.u;
        next[f.j][1+f.d]+=.5*f.u;
        int up=f.u>=0?f.i:f.j;
        double change=flux(dt,h,f,q[up][0]);
        next[f.i][0]-=change;
        if(f.j<N) next[f.j][0]+=change;
        else if(f.u>0){
            out+=area*f.u;
            massOut+=area*f.u*q[f.i][0];
        } else {
            in-=area*f.u;
            massIn-=area*f.u*ambient;
        }
    }
    double maxDiv=0;
    for(int i=0;i<N;i++) maxDiv=std::max(maxDiv,std::abs(div[i]));
    check(maxDiv<1e-8 && in>1e-6 && out>1e-6 && std::abs(in-out)<1e-10,"projection");
    // Ambient inflow carries mass with zero prescribed donor velocity.
    State exported{};
    exported[0]=dt*(massOut-massIn);
    for(auto f:faces) if(f.j==N && f.u>0)
        for(int d=1;d<=3;d++)
            exported[d]+=dt*area*f.u*q[f.i][0]*next[f.i][d];
    auto before=next;
    advect(q,next,faces,dt,h);
    State residual=exported;
    for(int i=0;i<N;i++){
        residual[0]+=volume*(next[i][0]-q[i][0]);
        for(int d=1;d<=3;d++)
            residual[d]+=volume*(next[i][d]-q[i][0]*before[i][d]);
    }
    std::cout<<std::setprecision(12)
             <<"door_faces,max_div_s_inv,in_m3_s,out_m3_s,in_kg_s,out_kg_s,mass_res_kg,"
               "px_res_kg_m_s,py_res_kg_m_s,pz_res_kg_m_s\n"
             <<door.size()<<','<<maxDiv<<','<<in<<','<<out<<','<<massIn<<','<<massOut;
    for(int d=0;d<=3;d++){
        check(std::abs(residual[d])<1e-12,"inventory");
        std::cout<<','<<residual[d];
    }
    std::cout<<'\n';
}
