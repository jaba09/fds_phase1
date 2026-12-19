#pragma once
#include <fstream>
#include <iomanip>
#include <cstdlib>
#include "transport.hpp"

// Fixed square volumes, one ledger per 20 cm slab. Positive inward side flux.
struct PlumeColumn {
    struct Ledger { double in=0,out=0,sideJ=0,top=0,topJ=0; };
    Ledger slab[2][12]{};
    std::ofstream file;
    static bool inside(int i,int r){
        return i<2592 && i%18>=9-r && i%18<9+r && i/18%12>=6-r && i/18%12<6+r;
    }
    PlumeColumn(){
        if(const char* path=std::getenv("ROOM_PLUME_CSV")){
            file.exceptions(std::ios::badbit|std::ios::failbit);
            file.open(path);
            file<<std::setprecision(16)<<"t,r,k,mass,energy,inward,outward,sideJ,top,topJ\n";
        }
    }
    void face(int i,int j,double mass,double energy){
        for(int r:{2,3}){
            bool a=inside(i,r),b=inside(j,r);
            auto& s=slab[r-2][i/216];
            if(a && b && j-i==216){ s.top+=mass; s.topJ+=energy; }
            if(a!=b){
                double m=a?-mass:mass;
                if(m>0) s.in+=m; else s.out-=m;
                s.sideJ+=a?-energy:energy;
            }
        }
    }
    void sample(double t,const transport::Cells& q,double V,double rho0,double cpT){
        for(int r:{2,3}) for(int k=0;k<12;k++){
            double m=0,e=0;
            for(int i=k*216;i<(k+1)*216;i++) if(inside(i,r)){
                m+=V*q[i][0]; e+=V*cpT*(rho0-q[i][0]);
            }
            auto& s=slab[r-2][k];
            file<<t<<','<<r<<','<<k<<','<<m<<','<<e<<','<<s.in<<','<<s.out<<','
                <<s.sideJ<<','<<s.top<<','<<s.topJ<<'\n';
        }
    }
};
