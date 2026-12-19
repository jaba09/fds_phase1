#pragma once
#include "pressure.hpp"

namespace room_grid {
constexpr int N=18*12*12;
constexpr double h=.2;

inline std::vector<pressure::Face> make_faces(){
    std::vector<pressure::Face> faces;
    for(int i=0;i<N;i++){
        int x=i%18,y=i/18%12,z=i/216;
        if(x<17) faces.push_back({i,i+1,0});
        else if(y>=4&&y<8&&z<10) faces.push_back({i,N,0});
        if(y<11) faces.push_back({i,i+18,1});
        if(z<11) faces.push_back({i,i+216,2});
    }
    return faces;
}
}
