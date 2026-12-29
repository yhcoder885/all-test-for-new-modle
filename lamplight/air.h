#pragma once
#include "film.h"
// Accumulated optical depth on frustum slices. Interpolate to visible geometry before the lens pass.
namespace air{
constexpr int S=10,A=W/S+2,B=H/S+2,L=48;
F grid[L+1][B][A];
template<bool ice> void fog(F t,F shift,F gust,F close,F opening=0){
 F far=ice?14.f:47.f;
 F step=far/L;
 F trans=ice?.354f+gust*.19f:.146f+gust*.049f-.109f*opening;
 F wx=ice?shift*.092f:shift;
 for(int y=0;y<B;y++)for(int x=0;x<A;x++){
 V v=cam.ray(x*S,y*S);F depth=0;F ds=step*v.len();
 for(int m=1;m<=L;m++){
 V p=cam.pos+v*((m-.5f)*step);
 F h=ice?p.y-clamp(p.z,-3.f,26.f)*.188f:p.y-1.12f;
 V q=ice?V{(p.x+wx)*.78f,h*.87f,(p.z+shift)*.44f}:V{(p.x-wx)*.22f,h*.71f,(p.z+shift*.22f)*.29f};
 F a=plume(q+V{.53f,-t*.27f,0}),b=plume(q*2.6f+V{t*.55f,a,0}),c=plume(q*.37f);
 F patch=sq(1.04f*a+.67f*b+.44f*c-.44f);
 F den=trans*((ice?.37f:.48f)+patch*1.32f);
 den+=((ice?.24f:.081f)+.109f*gust)*ss(ice?1.3f:1.41f,0,h)*patch;
 if constexpr(!ice)den+=.241f*bell((h-.29f)*4.16f)*sq(ss(.25f,.73f,.66f*b+.51f*a))*(1+gust);
 den+=close*(.9f+patch*1.8f);
 depth+=den*ds;
 grid[m][y][x]=1-expf(-depth*ss(0.f,ice?1.75f:2.6f,step*m));
 }}
 for(int y=0;y<H;y++){
 F b=y*(1.f/S);int j=b;b-=j;
 for(int x=0;x<W;x++){
 F a=x*(1.f/S);int i=a;a-=i;
 Pixel &p=field[W*y+x];
 F z=min(L-.01f,p.z/step);int k=z;z-=k;
 auto get=[&](int r){auto q=grid[r][j];return mix(mix(q[i],q[i+1],a),mix(grid[r][j+1][i],grid[r][j+1][i+1],a),b);};
 F w=mix(get(k),get(k+1),z);
 F second=get(ice?9:6);
 V d=cam.ray(x,y);
 F sky=ss(-.35f,.24f,d.y);
 F u=noise(d.x*5.f+(ice?t*.4f:-t*.32f),d.y*6.f-.15f*t);
 F shade= (u-.5f)*14.f+(second-.73f)*25.f;
 C c=ice?C(187,201,211)+C(28,24,19)*sky+one*(shade+7*gust):C(133,149,151)+C(21,20,18)*sky+one*shade;
 c+=one*(close*(ice?31:58));
 over(p.col,c,w);
 }}
}
}
