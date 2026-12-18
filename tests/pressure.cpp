// Unit cube, zero pressure at x=1, zero normal derivative elsewhere.
#include "../scripts/pressure.hpp"
#include <cmath>
#include <iostream>
#include <iomanip>

double verify(int n){
    using namespace pressure;
    const int count=n*n*n;
    const double h=1./n, pi=std::acos(-1.), k=pi/2;
    Field exact(count+1),rhs(count+1),p(count+1);
    vector<Face> faces;
    auto rho=[](double x){return 1/(1+x);};
    for(int i=0;i<count;i++){
        int a=i%n,b=i/n%n,c=i/(n*n);
        double x=(a+.5)*h,y=(b+.5)*h,z=(c+.5)*h;
        double yz=std::cos(pi*y)*std::cos(pi*z);
        exact[i]=std::cos(k*x)*yz;
        // h times -div((1+x) grad p), with dt=1.
        rhs[i]=h*((1+x)*(k*k+2*pi*pi)*exact[i]+k*std::sin(k*x)*yz);
        bool exitFace=a==n-1;
        double other=exitFace?1.:x+h;
        faces.push_back({i,exitFace?count:i+1,0,0,
                         coefficient(1,h,.5*(rho(x)+rho(other)),exitFace)});
        if(b<n-1) faces.push_back({i,i+n,1,0,coefficient(1,h,rho(x),false)});
        if(c<n-1) faces.push_back({i,i+n*n,2,0,coefficient(1,h,rho(x),false)});
    }
    solve(faces,p,rhs);
    double sum=0;
    for(int i=0;i<count;i++) sum+=(p[i]-exact[i])*(p[i]-exact[i]);
    return std::sqrt(sum/count);
}

int main(){
    double prev=0;
    std::cout<<"n,rms,order\n"<<std::setprecision(10);
    for(int n:{6,12,24}){
        double err=verify(n);
        std::cout<<n<<','<<err<<',';
        if(prev) std::cout<<std::log2(prev/err);
        std::cout<<'\n';
        if(!std::isfinite(err)||err<=0||(prev&&std::log2(prev/err)<1.8)) return 1;
        prev=err;
    }
}
