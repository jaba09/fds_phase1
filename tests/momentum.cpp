// Periodic translating shear wave. Cycle axes and reverse flow.
#include "../scripts/transport.hpp"
#include <cmath>
#include <iomanip>
#include <iostream>

using namespace transport;
State exact(double x,int axis,double speed){
    const double phase=2*std::acos(-1.)*x;
    State q{};
    q[0]=1+.25*std::sin(phase);
    q[axis+1]=speed*q[0];
    q[(axis+1)%3+1]=.2*std::cos(phase)*q[0];
    q[(axis+2)%3+1]=.1*std::sin(phase)*q[0];
    return q;
}

State inventory(const Cells& q){
    State total{};
    int count=int(q.size())-1;
    for(int i=0;i<count;i++){
        for(int k=0;k<4;k++) total[k]+=q[i][k]/count;
        for(int k=1;k<4;k++) total[4]+=.5*q[i][k]*q[i][k]/q[i][0]/count;
    }
    return total;
}

double run(int n,int axis,double speed,double prev){
    const int count=9*n;
    const double h=1./n,dt=.5*h;
    Cells q(count+1);
    Faces faces;
    for(int i=0;i<count;i++){
        q[i]=exact((i%n+.5)*h,axis,speed);
        int stride=1;
        for(int k=0;k<3;k++){
            int length=k==0?n:3, d=(axis+k)%3;
            int j=i+stride*((i/stride)%length==length-1?1-length:1);
            faces.push_back({i,j,d,q[i][d+1]/q[i][0]});
            stride*=length;
        }
    }
    State init=inventory(q);
    double drift=0,energy=init[4],uniform=0;
    for(int step=0;step<n;step++){
        Cells next(count+1);
        for(int i=0;i<count;i++) next[i][0]=q[i][0];
        for(auto f:faces){
            double change=flux(dt,h,f,q[f.u>=0?f.i:f.j][0]);
            next[f.i][0]-=change;
            next[f.j][0]+=change;
            next[f.i][1+f.d]+=.5*f.u;
            next[f.j][1+f.d]+=.5*f.u;
        }
        advect(q,next,faces,dt,h);
        q.swap(next);
        State now=inventory(q);
        for(int k=0;k<=4;k++) if(!std::isfinite(now[k])) throw std::runtime_error("nonfinite");
        for(int k=0;k<4;k++) drift=std::max(drift,std::abs(now[k]-init[k]));
        for(auto f:faces) if(f.d==axis) uniform=std::max(uniform,std::abs(f.u-speed));
        if(now[4]>energy+1e-12) throw std::runtime_error("kinetic energy growth");
        energy=now[4];
    }
    double sum=0;
    for(int i=0;i<count;i++){
        State ref=exact((i%n+.5)*h-speed*n*dt,axis,speed);
        for(int k=1;k<=3;k++) sum+=std::pow(q[i][k]-ref[k],2);
    }
    double err=std::sqrt(sum/count);
    std::cout<<axis<<','<<speed<<','<<n<<','<<err<<',';
    if(prev) std::cout<<std::log2(prev/err);
    std::cout<<','<<drift<<','<<uniform<<','<<init[4]-energy<<'\n';
    if(!(err>0)||drift>1e-11||uniform>1e-12||(prev&&std::log2(prev/err)<.85))
        throw std::runtime_error("momentum gate");
    return err;
}

int main(){
    std::cout<<std::setprecision(10)<<"axis,speed,n,rms,order,max_inventory_drift,max_axial_error,energy_loss\n";
    for(int axis=0;axis<3;axis++) for(double speed:{-.5,.5}){
        double prev=0;
        for(int n:{32,64,128}) prev=run(n,axis,speed,prev);
    }
}
