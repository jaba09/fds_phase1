#pragma once
#include <algorithm>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace pressure {
using std::vector;
using std::inner_product;
using std::fill;
using std::runtime_error;

inline double coefficient(double dt,double h,double rho,bool outlet){
    return dt/(h*rho)*(outlet?2:1);
}
using Field=vector<double>;
struct Face {int i,j,d; double u=0,b=0;};
inline double dot(const Field&a,const Field&b){
    return inner_product(a.begin(),a.end(),b.begin(),0.);
}
// A = incidence * diag(b) * incidence^T. N is the grounded exterior.
inline void solve(const vector<Face>& faces,Field& p,Field r){
    const int N=int(p.size())-1;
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
} // namespace pressure
