// Single-thread interior MAC projection. SI units, x fastest.
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <iomanip>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int N=18*12*12;
constexpr double h=.2,V=h*h*h,T0=293.15,R=1.204,C=1005,H=R*C*T0;
using Field=vector<double>;
using State=array<double,6>; // density, momentum xyz, soot and CO partial densities
struct Face {int i,j,d; double u=0,b=0;};
double dot(const Field&a,const Field&b){
    return inner_product(a.begin(),a.end(),b.begin(),0.);
}
// A = incidence * diag(b) * incidence^T. N is the grounded exterior.
void solve(const vector<Face>& faces,Field& p,Field r){
    Field z(N+1),v(N+1);
    auto apply=[&](const Field& x){
        fill(v.begin(),v.end(),0.);
        for(auto f:faces){
            double flux=f.b*(x[f.i]-x[f.j]);
            v[f.i]+=flux; v[f.j]-=flux;
        }
        v[N]=0;
    };
    apply(p);
    for(int i=0;i<N;i++) z[i]=r[i]-=v[i];
    double rr=dot(r,r);
    for(int k=0;rr>1e-20;k++){
        if(k>=500) throw runtime_error("pressure convergence");
        apply(z);
        double a=rr/dot(z,v);
        for(int i=0;i<N;i++){p[i]+=a*z[i];r[i]-=a*v[i];}
        double next=dot(r,r);
        for(int i=0;i<N;i++) z[i]=r[i]+next/rr*z[i];
        rr=next;
    }
}
int main(int argc,char**argv){
    string mode=argc>=2?argv[1]:"";
    bool pocket=mode=="pocket",fire=mode=="plume"||mode=="jet";
    if(argc>3||(argc==3&&string(argv[2])!="half")) return 2;
    if(!fire&&!pocket&&mode!="rest") return 2;
    vector<State> q(N+1);
    vector<Face> faces;
    Field p(N+1),source(N);
    q[N][0]=R;
    for(int i=0;i<N;i++){
        int x=i%18,y=i/18%12,z=i/216;
        if(x<17) faces.push_back({i,i+1,0});
        else if(y>=4&&y<8&&z<10) faces.push_back({i,N,0});
        if(y<11) faces.push_back({i,i+18,1});
        if(z<11) faces.push_back({i,i+216,2});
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
    double end=mode=="jet"?3:1,t=0,heat=0,div=0,cfl=0,peakW=0,jet=0,jetT=0;
    int steps=0;
    cout<<setprecision(12)<<"s,C,kg,kg,kg,m\nTime,T_room_mean,mass,soot,CO,soot_height\n";
    while(true){
        State a=totals();
        double mean=0,moment=0;
        for(int i=0;i<N;i++){
            mean+=T0*(R/q[i][0]-1)/N;
            moment+=V*q[i][4]*(i/216+.5)*h;
        }
        cout<<t<<','<<20+mean<<','<<a[0]<<','<<a[4]<<','<<a[5]<<','<<(pocket?moment/a[4]:0)<<'\n';
        for(int d:{0,1,4,5})
            if(abs(a[d]+out[d]-initial[d]-(d==1?heat:0))>(d==1?.001:1e-10))
                throw runtime_error("inventory");
        if(t>=end-1e-11){
            cerr<<mode<<" steps="<<steps<<" max_div_error="<<div<<" CFL="<<cfl
                <<" peak_w="<<peakW<<" jet_u="<<jet<<" jet_delta_K="<<jetT
                <<" mass_residual_kg="<<a[0]+out[0]-initial[0]
                <<" energy_residual_J="<<a[1]+out[1]-initial[1]-heat<<'\n';
            if((pocket&&moment/a[4]<=.61)||(fire&&peakW<.1)||
               (mode=="jet"&&(jet<.05||jetT<1))||(mode=="rest"&&(mean!=0||peakW!=0))) return 1;
            break;
        }
        double dt=min(argc==3?.005:.01,end-t),ramp=min(1.,t+.5*dt);
        Field rhs(N+1),balance(N+1),loss(N+1);
        for(int i=0;i<N;i++){
            rhs[i]=h*source[i]*ramp/H;
            heat+=source[i]*ramp*dt*V;
        }
        for(auto& f:faces){
            int i=f.i,j=f.j,d=f.d+1;
            double rho=.5*(q[i][0]+q[j][0]);
            f.b=dt/(h*rho)*(j==N?2:1);
            // Reuse projected faces plus the preceding transport increment.
            if(d==3) f.u+=dt*9.81*(R/rho-1);
            rhs[i]-=f.u; rhs[j]+=f.u;
        }
        rhs[N]=0;
        solve(faces,p,rhs);
        vector<State> next=q;
        for(int i=0;i<N;i++) next[i][1]=next[i][2]=next[i][3]=0;
        for(auto& f:faces){
            int i=f.i,j=f.j,d=f.d+1;
            f.u+=f.b*(p[i]-p[j]);
            balance[i]+=f.u; balance[j]-=f.u;
            next[i][d]+=.5*f.u; next[j][d]+=.5*f.u;
            int up=f.u>=0?i:j;
            loss[up]+=abs(f.u)*dt/h;
            for(int k:{0,4,5}){
                double flux=dt/h*f.u*q[up][k];
                next[i][k]-=flux;
                if(j<N) next[j][k]+=flux;
                else out[k]+=V*flux;
            }
            if(j==N) out[1]+=V*dt/h*f.u*C*T0*(R-q[up][0]);
            if(d==3) peakW=max(peakW,f.u);
            if(d==1&&i/216==11&&i%18==11&&i/18%12==5){
                jet=max(jet,f.u); jetT=max(jetT,T0*(R/q[j][0]-1));
            }
        }
        // Advect reconstructed velocity using the same mass flux.
        auto velocity=next;
        for(int i=0;i<N;i++) for(int d=1;d<=3;d++) next[i][d]*=q[i][0];
        for(auto f:faces){
            int up=f.u>=0?f.i:f.j;
            for(int d=1;d<=3;d++){
                double flux=up==N?0:dt/h*f.u*q[up][0]*velocity[up][d];
                next[f.i][d]-=flux;
                if(f.j<N) next[f.j][d]+=flux;
            }
        }
        next[N]=q[N];
        for(int i=0;i<N;i++){
            div=max(div,abs(balance[i]/h-source[i]*ramp/H));
            cfl=max(cfl,loss[i]);
            for(double x:next[i]) if(!isfinite(x)) throw runtime_error("nonfinite");
            if(div>1e-7||cfl>=1||next[i][0]<=0||next[i][4]<0||next[i][5]<0||
               next[i][4]+next[i][5]>next[i][0]) throw runtime_error("bounds");
        }
        // Interpolate changes only, avoiding repeated smoothing of the face field.
        for(auto& f:faces){
            int d=f.d+1;
            auto delta=[&](int i){return next[i][d]/next[i][0]-velocity[i][d];};
            f.u+=f.j==N?delta(f.i):.5*(delta(f.i)+delta(f.j));
        }
        q.swap(next); t+=dt; steps++;
    }
}
