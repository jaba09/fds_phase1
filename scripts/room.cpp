// Single-thread interior MAC projection. SI units, x fastest.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <fstream>
#include <iomanip>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
#include "room_grid.hpp"
using room_grid::N;
using room_grid::h;
constexpr double V=h*h*h,T0=293.15,R=1.204,C=1005,H=R*C*T0;
#include "pressure.hpp"
using pressure::Face;
using pressure::Field;
using pressure::solve;
#include "transport.hpp"
#include "plume_column.hpp"
#include "tracer.hpp"
using transport::State;
int main(int argc,char**argv){
    string mode=argc>=2?argv[1]:"";
    bool benchmark=mode=="room"||mode=="pilot";
    bool pocket=mode=="pocket",fire=benchmark||mode=="plume"||mode=="jet";
    string option=argc==3?argv[2]:"";
    bool reservoir=option=="reservoir";
    bool inlet=option=="inlet"||reservoir;
    bool lateral=option=="lateral";
    bool vertical=option=="vertical",filter=option=="filter";
    double D=(lateral||vertical||option=="mix")?.01:0.; // m²/s, sensitivity only
    bool tracing=mode=="pilot" && (option=="zero" || option=="paired" || option=="pulse");
    if(argc>3||(!option.empty()&&option!="half"&& !inlet && !filter && !D && !tracing)) return 2;
    if(!fire&&!pocket&&mode!="rest") return 2;
    Tracer tracer(option);
    vector<State> q(N+1);
    auto faces=room_grid::make_faces();
    Field p(N+1),source(N);
    q[N][0]=R;
    for(int i=0;i<N;i++){
        int x=i%18,y=i/18%12,z=i/216;
        bool center=x>=8&&x<10&&y>=5&&y<7;
        if(center&&z==0&&fire) source[i]=25000/V;
        q[i][0]=R;
        if(pocket&&center&&z>=2&&z<4){
            q[i][0]=R*T0/(T0+80);
            q[i][4]=.001*q[i][0]; q[i][5]=.002*q[i][0];
        }
    }
    auto totals=[&](){
        State a{};
        for(int i=0;i<N;i++) for(int d:{0,4,5}) a[d]+=V*q[i][d];
        a[1]=C*T0*(R*N*V-a[0]);
        return a;
    };
    State initial=totals(),out{};
    double end=benchmark?(mode=="pilot"?10:120):(mode=="jet"?3:1),t=0,heat=0,div=0,cfl=0,peakW=0,jet=0,jetT=0;
    // Optional observation only. Cumulative exports use the projected face
    // velocities and upwind donor states of the conservative update.
    ofstream layers;
    array<double,12> mDoor{},eDoor{},eUp{};
    if(const char* path=getenv("ROOM_LAYER_CSV")){

        layers.exceptions(ios::badbit|ios::failbit);
        layers.open(path);
        layers<<setprecision(15)<<"t,k,room_C,slice_C,mass_kg,stored_J,door_kg,door_J,up_J";
        for(int x=0;x<18;x++) layers<<",x"<<x;
        layers<<'\n';
    }
    ofstream circulation;
    array<double,12> rise{},fall{},warm{},cool{};
    if(const char* path=getenv("ROOM_CIRCULATION_CSV")){
        circulation.exceptions(ios::badbit|ios::failbit);
        circulation.open(path);
        circulation<<setprecision(15)<<"t,k,rise_kg,fall_kg,rise_J,fall_J\n";
    }
    PlumeColumn column;
    int steps=0;
    double faceLow=0,faceHigh=0;
    double incoming=0,outgoing=0;
    if(benchmark){
        cout<<setprecision(12)<<"s,C,kg,kg,kg,kg,C,C,C,C,C,C,m/s,m/s,m/s,m/s,m/s,J,J,m/s,m/s,m/s,m/s,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C,C\n"
            <<"Time,T_room_mean,mass,in_kg,out_kg,net_export_kg";
        for(double z:{.3,.6,1.,1.4,1.8,2.2}) cout<<",T_center_z"<<z;
        for(double z:{.3,.6,1.,1.4,1.8}) cout<<",U_door_z"<<z;
        cout<<",storage_J,export_J,cell09,cell11,face09,face11,axis21,axis23";
        for(int x=0;x<18;x++) cout<<",slice_"<<x;
        cout<<'\n';
    } else cout<<setprecision(12)<<"s,C,kg,kg,kg,m\nTime,T_room_mean,mass,soot,CO,soot_height\n";
    while(true){
        State a=totals();
        if(tracing) tracer.sample(t,q,a,out);
        if(column.file.is_open()) column.sample(t,q,V,R,C*T0);
        if(circulation.is_open() && abs(t-round(t))<1e-8)
            for(int k=0;k<11;k++) circulation<<round(t)<<','<<k<<','<<rise[k]<<','<<fall[k]
                <<','<<warm[k]<<','<<cool[k]<<'\n';
        if(layers.is_open() && abs(t-round(t))<1e-8){
            for(int k=0;k<12;k++){
                double room=0,slice=0,mass=0;
                for(int i=216*k;i<216*(k+1);i++){
                    double temp=20+T0*(R/q[i][0]-1);
                    room+=temp/216;
                    if(i/18%12==6) slice+=temp/18;
                    mass+=V*q[i][0];
                }
                layers<<round(t)<<','<<k<<','<<room<<','<<slice<<','<<mass<<','
                      <<C*T0*(R*216*V-mass)<<','<<mDoor[k]<<','<<eDoor[k]<<','<<eUp[k];
                for(int x=0;x<18;x++) layers<<','<<20+T0*(R/q[216*k+108+x][0]-1);
                layers<<'\n';
            }
        }
        double mean=0,moment=0;
        for(int i=0;i<N;i++){
            mean+=T0*(R/q[i][0]-1)/N;
            moment+=V*q[i][4]*(i/216+.5)*h;
        }
        if(benchmark){
            cout<<t<<','<<20+mean<<','<<a[0]<<','<<incoming<<','<<outgoing<<','<<out[0];
            // Symmetric interpolation at the axis and door probe coordinates.
            auto sample=[&](double z,bool door){
                double value=0;
                for(int k=0;k<12;k++){
                    double weight=max(0.,1.-abs(z/h-k-.5));
                    for(int y:{5,6}) for(int x:{8,9}){
                        const auto& cell=q[(door?17:x)+18*y+216*k];
                        value+=.25*weight*(door?cell[1]/cell[0]:20+T0*(R/cell[0]-1));
                    }
                }
                return value;
            };
            for(double z:{.3,.6,1.,1.4,1.8,2.2}) cout<<','<<sample(z,false);
            for(double z:{.3,.6,1.,1.4,1.8}) cout<<','<<sample(z,true);
            cout<<','<<a[1]-initial[1]<<','<<out[1]<<','<<sample(.9,true)<<','<<sample(1.1,true)
                <<','<<faceLow<<','<<faceHigh<<','<<sample(2.1,false)<<','<<sample(2.3,false);
            for(int x=0;x<18;x++) cout<<','<<20+T0*(R/q[x+18*6+216*5][0]-1);
            cout<<'\n';
        } else cout<<t<<','<<20+mean<<','<<a[0]<<','<<a[4]<<','<<a[5]<<','<<(pocket?moment/a[4]:0)<<'\n';
        for(int d:{0,1,4,5})
            if(abs(a[d]+out[d]-initial[d]-tracer.added[d]-(d==1?heat:0))>(d==1?.001:1e-10))
                throw runtime_error("inventory");
        if(t>=end-1e-8){
            cerr<<mode<<" steps="<<steps<<" max_div_error="<<div<<" CFL="<<cfl
                <<" peak_w="<<peakW<<" jet_u="<<jet<<" jet_delta_K="<<jetT
                <<" mass_residual_kg="<<a[0]+out[0]-initial[0]
                <<" energy_residual_J="<<a[1]+out[1]-initial[1]-heat<<'\n';
            if((pocket&&moment/a[4]<=.61)||(fire&&peakW<.1)||
               (mode=="jet"&&(jet<.05||jetT<1))||(mode=="rest"&&(mean!=0||peakW!=0))) return 1;
            break;
        }
        double dt=min(option=="half"?.005:.01,end-t),ramp=min(1.,t+.5*dt);
        double mix=D*dt/(h*h);
        Field rhs(N+1),balance(N+1),loss(N+1);
        for(int i=0;i<N;i++){
            rhs[i]=h*source[i]*ramp/H;
            heat+=source[i]*ramp*dt*V;
        }
        for(auto& f:faces){
            int i=f.i,j=f.j,d=f.d+1;
            double rho=.5*(q[i][0]+q[j][0]);
            f.b=pressure::coefficient(dt,h,rho,j==N);
            // Reuse projected faces plus the preceding transport increment.
            if(d==3) f.u+=dt*9.81*(R/rho-1);
            // Exterior at rest: p_b + rho_ambient*u_n²/2 = 0 on inflow.
            // Lag the boundary speed; retain zero static pressure on outflow.
            if(reservoir && j==N && f.u<0) f.u+=f.b*.5*R*f.u*f.u;
            rhs[i]-=f.u; rhs[j]+=f.u;
        }
        rhs[N]=0;
        solve(faces,p,rhs);
        faceLow=faceHigh=0;
        vector<State> next=q;
        for(int i=0;i<N;i++) next[i][1]=next[i][2]=next[i][3]=0;
        for(auto& f:faces){
            int i=f.i,j=f.j,d=f.d+1;
            f.u+=f.b*(p[i]-p[j]);
            if(j==N && (i/18%12==5 || i/18%12==6)){
                if(i/216==4) faceLow+=.5*f.u;
                if(i/216==5) faceHigh+=.5*f.u;
            }
            balance[i]+=f.u; balance[j]-=f.u;
            next[i][d]+=.5*f.u; next[j][d]+=.5*f.u;
            int up=f.u>=0?i:j;
            loss[up]+=abs(f.u)*dt/h;
            double exchange=((vertical && d!=3)||(lateral && d==3))?0.:mix;
            if(j<N){loss[i]+=exchange;loss[j]+=exchange;}
            for(int k:{0,4,5}){
                double flux=transport::scalar_change(q,f,k,dt,h,exchange);
                next[i][k]-=flux;
                if(j<N) next[j][k]+=flux;
                else {
                    out[k]+=V*flux;
                    if(k==0){
                        incoming+=max(0.,-V*flux);
                        outgoing+=max(0.,V*flux);
                    }
                }
            }
            if(column.file.is_open()){
                double dm=V*transport::scalar_change(q,f,0,dt,h,exchange);
                column.face(i,j,dm,C*T0*(R*V*dt/h*f.u-dm));
            }
            if(circulation.is_open() && d==3){
                double vol=V*dt/h*abs(f.u);
                (f.u>=0?rise:fall)[i/216]+=vol*q[up][0];
                (f.u>=0?warm:cool)[i/216]+=vol*C*T0*(R-q[up][0]);
            }
            if(layers.is_open()){
                double energy=V*dt/h*f.u*C*T0*(R-q[up][0]);
                if(j==N){
                    mDoor[i/216]+=V*dt/h*f.u*q[up][0];
                    eDoor[i/216]+=energy;
                }
                if(d==3) eUp[i/216]+=energy+V*exchange*C*T0*(q[j][0]-q[i][0]);
            }
            if(j==N) out[1]+=V*dt/h*f.u*C*T0*(R-q[up][0]);
            if(d==3) peakW=max(peakW,f.u);
            if(d==1&&i/216==11&&i%18==11&&i/18%12==5){
                jet=max(jet,f.u); jetT=max(jetT,T0*(R/q[j][0]-1));
            }
        }
        // Observe the projection and advective increment on the strongest inflow.
        if(benchmark){
            double minU=0, power=0, correction=0, donor=0;
            int id=-1;
            for(const auto& f:faces) if(f.j==N && f.u<0){
                if(inlet) power-=.5*R*h*h*f.u*f.u*f.u;
                if(f.u<minU){
                    minU=f.u; id=f.i; correction=f.b*p[id]; donor=next[id][1];
                }
            }
            transport::advect(q,next,faces,dt,h,mix,inlet,vertical,filter,lateral);
            if(id>=0 && (steps%100==0 || minU < -8))
                cerr<<"door t="<<t+dt<<" cell="<<id<<" u="<<minU
                    <<" pressure_du="<<correction<<" transport_du="<<next[id][1]/next[id][0]-donor
                    <<" incoming_kinetic_W="<<power<<'\n';
        } else transport::advect(q,next,faces,dt,h,mix,inlet,vertical,filter,lateral);
        next[N]=q[N];
        if(tracing) tracer.release(next,t,dt,V);
        for(int i=0;i<N;i++){
            div=max(div,abs(balance[i]/h-source[i]*ramp/H));
            cfl=max(cfl,loss[i]);
            for(double x:next[i]) if(!isfinite(x)) throw runtime_error("nonfinite");
            if(div>1e-7||cfl>=1||next[i][0]<=0||next[i][4]<0||next[i][5]<0||
               next[i][4]+next[i][5]>next[i][0]){
                cerr<<"bounds failure step="<<steps+1<<" t="<<t+dt<<" cell="<<i
                    <<" max_div_error="<<div<<" max_CFL="<<cfl<<" rho="<<next[i][0]
                    <<" soot="<<next[i][4]<<" CO="<<next[i][5]<<'\n';
                cout.flush();
                return 1;
            }
        }
        q.swap(next); t+=dt; steps++;
    }
}
