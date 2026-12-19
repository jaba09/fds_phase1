#pragma once
#include "transport.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <string>

// Passive mass labels replace an equal amount of unlabelled carrier.
struct Tracer {
    std::string mode;
    std::ofstream file;
    transport::State added{};
    explicit Tracer(const std::string& option):mode(option){
        if(mode!="zero" && mode!="paired" && mode!="pulse") return;
        if(std::ifstream("tracer.csv")) throw std::runtime_error("existing tracer.csv");
        file.exceptions(std::ios::badbit|std::ios::failbit);
        file.open("tracer.csv");
        file<<std::setprecision(16)<<"t,soot_in,CO_in,soot_mass,CO_mass,soot_out,CO_out,max_soot,max_CO,max_sum,max_ratio_error\n";
    }
    void release(transport::Cells& q,double t,double dt,double v){
        if(mode=="zero") return;
        auto pulse=[&](double a,double b){return std::max(0.,std::min(t+dt,b)-std::max(t,a));};
        const double soot=1e-4*pulse(.505,4.505);
        const double co=mode=="paired"?2*soot:2e-4*pulse(2.255,5.255);
        added[4]+=soot;
        added[5]+=co;
        for(int y:{5,6}) for(int x:{8,9}){
            auto& cell=q[x+18*y];
            cell[4]+=soot/(4*v);
            cell[5]+=co/(4*v);
        }
    }
    void sample(double t,const transport::Cells& q,const transport::State& a,const transport::State& out){
        double s=0,c=0,sum=0,err=0;
        for(auto& cell:q){
            double x=cell[4]/cell[0],y=cell[5]/cell[0];
            s=std::max(s,x); c=std::max(c,y); sum=std::max(sum,x+y);
            err=std::max(err,std::abs(y-2*x));
        }
        file<<t<<','<<added[4]<<','<<added[5]<<','<<a[4]<<','<<a[5]<<','<<out[4]<<','<<out[5]
            <<','<<s<<','<<c<<','<<sum<<','<<err<<'\n';
    }
};
