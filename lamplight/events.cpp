#define NO_MAIN
#include "water.h"
#include "rime.h"

struct Contact {
    const char *kind;
    F t,pan,weight;
};
int main() {
    vector<Contact> cues;
    auto feet=[&](const char *kind,const auto &steps,F start){
        int side=-1,i=0;
        for(F t:steps){
            F load=1+.24f*sinf(19.1f*(i++)+4.6f);
            cues.push_back({kind,t+start,side*.31f,load});
            side=-side;
        }
    };
    feet("wet",wetSteps,0);
    feet("grass",fieldSteps,15.7f);
    feet("ice",iceSteps,28.9f);

    // Birth, rather than the first frame above a size threshold, puts a bead
    // at its actual contact point before it has merged or started to run.
    water::simulate();
    for(const auto &drop:water::arrivals){
        if(drop.birth<0||drop.birth>=16.5f||drop.r<5.7f)continue;
        if(drop.x<-drop.r||drop.x>W+drop.r||drop.y<-drop.r||drop.y>H+drop.r)continue;
        cues.push_back({"glass",drop.birth,2*drop.x/W-1,drop.r/34.f});
    }
    for(const auto &flake:rime::score) {
        F time=28.9f+flake.time;
        F pan=2*flake.x-1;
        cues.push_back({"rime",time,pan,flake.scale/65.f});
        // A large accretion starts to shear on the melt film halfway
        // through its life. Radius and fall determine the release energy.
        F slip=time+.594f*flake.life;
        if(flake.scale>26.f&&slip<40.18f&&flake.fall>108.f)
            cues.push_back({"slip",slip,pan,flake.fall/360.f});
    }
    stable_sort(cues.begin(),cues.end(),[](auto a,auto b){return a.t<b.t;});
    puts("name,time,balance,weight");
    for(auto c:cues)printf("%s,%.7f,%.6f,%.6f\n",c.kind,c.t,c.pan,c.weight);
}

