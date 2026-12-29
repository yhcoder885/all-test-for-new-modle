#define NO_MAIN
#include "field.h"
#include "water.h"
int main(){
 puts("name,time,balance,weight");
 auto feet=[](const char* name,auto &events,F start){
 int side=-1,i=0;
 for(F x:events){printf("%s,%.6f,%f,%f\n",name,x+start,side*.31f,1+.24f*sinf(19.1f*(i++)+4.6f));side=-side;}
 };
 feet("wet",wetSteps,0);feet("grass",fieldSteps,15.7f);feet("ice",iceSteps,28.9f);
 water::simulate();
 unordered_set<int> drop;
 for(const auto &f:water::frames)for(const auto& d:f){
 if(d.birth<0||d.r<12)continue;
 if(drop.insert(int(10000*d.phase)).second)
 printf("glass,%.7f,%f,%f\n",d.birth,2*d.x/W-1,d.r/34);
 }
}
