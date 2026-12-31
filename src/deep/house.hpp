#pragma once
// Receive the opening chapter's cottage mesh in a second renderer.
// A metric similarity transform relocates it to the flooded ridge.
static v cabincenter(10.34f,1.98f,88.f);
static v bulblight;
namespace flooded {
using V=v;
constexpr V up=Y;
constexpr int WIN=GLOW,CLAP=HULL,POST=FRAME;
struct A{v p,col;};
struct R:Rng{
 R(u32 seed):Rng(scramble(seed)){}
 float operator()(){return rand01(n+=0x9e3779b9u);}
 float f(float a,float b){return ler(a,b,(*this)());}
 float s(){return 2.f*(*this)()-1.f;}
};
static v norm(v x,v y){return unit(cross(x,y));}
static v delta(v P){return rotate(P,Y,.103f)*1.149f;}
static v mapAt(v P){return cabincenter+delta(P);}
static Mat mat(v c,int tag){
 if(tag==WIN)return {GLOW,73,c*v(1.39f,1.52f,1.77f)};
 float scale=tag==HULL?3.36f:tag==FRAME?2.02f:1.35f;
 return {uint16_t(tag),1,c*scale};
}
static void make(Scene&s){
 v house(0);
 auto sm=[](float a,float b,float x){return step(a,b,x);};
 auto nf=[](float a,float b){return sn(a,b);};
 auto box=[&](v o,v a,v b,v c,v tint,int kind){
  s.box(mapAt(o),delta(a),delta(b),delta(c),mat(tint,kind));
 };
 auto panel=[&](v a,v b,v c,v d,v tint,int kind){
  s.rect(mapAt(a),mapAt(b),mapAt(c),mapAt(d),mat(tint,kind));
 };
 auto tri=[&](A a,A b,A c,int kind){
  v n=unit(delta(cross(b.p-a.p,c.p-a.p)));
  s.face(s.vertex(mapAt(a.p),n),s.vertex(mapAt(b.p),n),s.vertex(mapAt(c.p),n),mat((a.col+b.col+c.col)/3,kind));
 };
 auto face=[&](A a,A b,A c,A d,int kind){
  tri(a,b,c,kind);tri(c,d,a,kind);
 };
 auto roundBar=[&](v a,v b,float r1,float r2,v tint,int tag,int sides=7){
  s.rod(mapAt(a),mapAt(b),r1*1.149f,r2*1.149f,mat(tint,tag),sides,true);
 };
 #include "../shared/house.inc"
 bulblight=mapAt(v(-1.72f,1.49f,-3.42f));
 // The water has undermined the plinth and exposed the footings.
 box(v(0,-.63f,0),X*4.62f,Y*.664f,Z*3.33f,v(.041f,.043f,.041f),CLAP);
 for(int i=-3;i<=4;i++)roundBar(v(i,-.08f,-3.45f),v(i,-2.78f,-3.5f),.095f,.121f,v(.053f,.034f,.019f),POST);
}
}
static void cabin(Scene&s){flooded::make(s);}
