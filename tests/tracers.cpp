#include "../scripts/transport.hpp"
#include <iostream>
#include <cmath>
using namespace transport;

// Periodic advection-diffusion of conserved mass and two partial densities.
State exact(double x,double t,double u,double D){
    double k=2*std::acos(-1.),phase=k*(x-u*t),a=std::exp(-D*k*k*t);
    return {1+.2*a*std::sin(phase),0,0,0,.001*(1+.5*a*std::cos(phase)),
            .002*(1+.4*a*std::sin(phase))};
}
int main(){
    std::cout<<"speed,D,n,soot_L1,CO_L1,max_drift,soot_order,CO_order\n";
    for(double u:{-.5,.5}) for(double D:{0.,.01}){
        State prev{};
        for(int n:{32,64,128}){
            double h=1./n;
            int steps=std::ceil(.5*(std::abs(u)/h+2*D/(h*h))/.5);
            double dt=.5/steps,mix=D*dt/(h*h);
            Cells q(n+1);
            for(int i=0;i<n;i++) q[i]=exact((i+.5)*h,0,u,D);
            double drift=0;
            for(int s=0;s<steps;s++){
                Cells next=q;
                for(int i=0;i<n;i++){
                    int j=(i+1)%n;
                    for(int k:{0,4,5}){
                        double change=scalar_change(q,{i,j,0,u},k,dt,h,mix);
                        next[i][k]-=change;
                        next[j][k]+=change;
                    }
                }
                q.swap(next);
                State mean{};
                for(int i=0;i<n;i++){
                    if(!(q[i][0]>0 && q[i][4]>=0 && q[i][5]>=0 && q[i][4]+q[i][5]<=q[i][0])) return 1;
                    for(int k:{0,4,5}) mean[k]+=h*q[i][k];
                }
                for(int k:{0,4,5}) drift=std::max(drift,std::abs(mean[k]-(k==0?1:k==4?.001:.002)));
            }
            State err{},order{};
            for(int i=0;i<n;i++){
                auto ref=exact((i+.5)*h,.5,u,D);
                for(int k:{4,5}) err[k]+=h*std::abs(q[i][k]/q[i][0]-ref[k]/ref[0]);
            }
            for(int k:{4,5}) if(prev[k]) order[k]=std::log2(prev[k]/err[k]);
            std::cout<<u<<','<<D<<','<<n<<','<<err[4]<<','<<err[5]<<','<<drift<<','<<order[4]<<','<<order[5]<<'\n';
            if(drift>1e-12 || (n>32 && !(order[4]>0 && order[5]>0))) return 1;
            prev=err;
        }
    }
}
