#version 300 es
precision highp float;
precision highp int;
layout(location=0) in vec3 coords;
layout(location=1) in vec4 normals;
layout(location=2) in vec4 color;
layout(location=3) in vec2 atlas;
layout(location=4) in vec4 fx;
layout(location=5) in vec4 joints;
layout(location=6) in vec4 weights;
layout(location=7) in float morphId;
uniform highp sampler2D skin;
uniform highp sampler2D deltas;
uniform highp sampler2D correction;
uniform ivec2 postRange;
uniform vec4 turn;
uniform vec4 lens;
uniform vec2 pivot;
uniform vec2 expression;
uniform int pass;
uniform bool deform;
uniform bool morph;
uniform bool wires;
out vec3 pastel;
out vec3 printed;
out float pen;
vec3 rotateQ(vec4 q,vec3 x){return x+2.*cross(q.xyz,cross(q.xyz,x)+q.w*x);}
vec3 toLinear(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
void main(){
 vec3 p=coords/64.+vec3(0.,0.,370.);
 vec3 N=normals.xyz/127.;
 pen=normals.w/40.;
 int bits=int(color.w+.5);
 int typ=bits>>2;
 if(morph&&morphId>.5){
  int i=int(morphId);
  p+=texelFetch(deltas,ivec2(i%512,i/512),0).xyz;
 }
 printed=vec3(atlas,fx.x);
 if(typ==2||typ==3){
  printed.y=(86.+p.z)/887.;
  printed.x-=expression.y*fx.z*.01;
 }
 if(deform){
  // Normalized dual quaternion skinning with antipodal blending.
  int i=int(joints.x);
  vec4 q=texelFetch(skin,ivec2(0,i),0);
  vec4 d=texelFetch(skin,ivec2(1,i),0);
  if(weights.x<.9999){
   vec4 ref=q;
   q*=weights.x;d*=weights.x;
   for(int j=1;j<4;++j){
    float w=weights[j];if(w==0.)break;
    int u=int(joints[j]);vec4 a=texelFetch(skin,ivec2(0,u),0);
    if(dot(a,ref)<0.)w=-w;
    q+=a*w;d+=texelFetch(skin,ivec2(1,u),0)*w;
   }
  }
  float norm=inversesqrt(max(dot(q,q),1.e-10));
  q*=norm;d*=norm;
  p=rotateQ(q,p)+2.*(q.w*d.xyz-d.w*q.xyz+cross(q.xyz,d.xyz));
  N=rotateQ(q,N);
 }
 // Match the two Blender surfaces where Catmull-Clark follows the armature.
 int k=gl_VertexID-postRange.x;
 if(k>=0 && k<postRange.y){
  p+=texelFetch(correction,ivec2(k%512,k/512),0).xyz;
 }
 if(pass==1){
  p+=pen*N;
  int ink=bits&3;
  vec3 rgb=ink==0?vec3(27,20,46):ink==1?vec3(80,42,58):ink==2?vec3(105,85,134):vec3(151,129,180);
  pastel=toLinear(rgb/255.);printed.z=0.;
 }else if(pass==2){
  pastel=vec3(.099,.067,.21);printed.z=0.;
 }else{
  pastel=toLinear(color.rgb/255.);
  if(wires){pastel=mix(vec3(.866,.85,.954),pastel,.22);printed.z=0.;}
  else if(typ==4){pastel=mix(pastel,vec3(1.,.31855,.26225),expression.x*fx.y);}
 }
 p-=vec3(0.,pivot.x,pivot.y);
 float right=p.x*turn.x+p.y*turn.y;
 float towards=p.x*turn.y-p.y*turn.x;
 float up=p.z*turn.z-towards*turn.w;
 float z=p.z*turn.w+towards*turn.z;
 gl_Position=vec4(vec2(right,up)*lens.xy+lens.zw,-z*.00096-(pass==2?.00043:0.),1.);
}
