// Unit test for conservative soot/CO exchange on the room grid.
// Prescribed U-shaped throughflow from lower door to upper door.
// No heat, chemistry or pressure solve. Constant bulk density.
#include "../scripts/room_grid.hpp"
#include "../scripts/transport.hpp"
#include <iostream>
#include <iomanip>
#include <cmath>

using namespace room_grid;
using namespace transport;

int main(){
    constexpr double dt=.05,u=1.,rho=1.204,V=h*h*h;
    auto faces=make_faces();
    for(auto& f:faces){
        int x=f.i%18,y=f.i/18%12,z=f.i/216;
        if(y<4||y>=8) continue;
        if(f.d==0 && (z==2 || z==7)) f.u=z==2?-u:u;
        if(f.d==2 && x==0 && z>=2 && z<7) f.u=u;
    }
    std::cout<<std::setprecision(10)<<"D,soot_out_kg,CO_in_kg,CO_out_kg,max_budget_error_kg,max_density_error\n";
    for(double D:{0.,.01}){
        Cells q(N+1);
        for(int i=0;i<=N;i++){
            q[i][0]=rho;
            if(i<N) q[i][4]=rho*.001;
            else q[i][5]=rho*.002;
        }
        State incoming{},outgoing{};
        double drift=0,rhoerr=0;
        for(int step=0;step<240;step++){
            Cells next=q;
            for(auto f:faces){
                for(int k:{0,4,5}){
                    double amount=scalar_change(q,f,k,dt,h,D*dt/(h*h));
                    next[f.i][k]-=amount;
                    if(f.j<N) next[f.j][k]+=amount;
                }
                // Independent signed boundary quadrature, no diffusive exchange.
                if(f.j==N) for(int k:{4,5}){
                    if(f.u<0) incoming[k]-=h*h*dt*f.u*q[N][k];
                    else outgoing[k]+=h*h*dt*f.u*q[f.i][k];
                }
            }
            q.swap(next);
            State total{};
            for(int i=0;i<N;i++){
                rhoerr=std::max(rhoerr,std::abs(q[i][0]-rho));
                if(!(q[i][4]>=0 && q[i][5]>=0 && q[i][4]+q[i][5]<=.002000001*rho)) return 1;
                for(int k:{4,5}) total[k]+=V*q[i][k];
            }
            for(int k:{4,5}){
                double initial=k==4?N*V*rho*.001:0;
                drift=std::max(drift,std::abs(total[k]+outgoing[k]-incoming[k]-initial));
            }
        }
        std::cout<<D<<','<<outgoing[4]<<','<<incoming[5]<<','<<outgoing[5]<<','<<drift<<','<<rhoerr<<'\n';
        if(!(drift<1e-12 && rhoerr<1e-12 && outgoing[4]>0 && incoming[4]==0 &&
             outgoing[5]>0 && outgoing[5]<incoming[5] &&
             std::abs(incoming[5]-12*4*h*h*u*rho*.002)<1e-12)) return 1;
    }
}
