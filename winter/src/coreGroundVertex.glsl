uniform sampler2D trackTex,field;
uniform float quality,shore;
varying vec3 ws,coastNormal;
void main(){
 coastNormal=vec3(0.);
 if(shore>.5){
  vec2 u=position.xz/64.+.5;
  float press=texture2D(trackTex,u).r-.5019607843;
  ws=position;
  ws.y+=press*.085;
  coastNormal=normal;
  gl_Position=projectionMatrix*viewMatrix*vec4(ws,1.);return;
 }
 // 稠密区位置对齐到世界网格的整倍数，外圈的采样间隔指数增长，仍与近处连成一个拓扑。
 vec2 a=abs(position.xy);
 float dense=quality<.5?.695:quality<1.5?.62:quality<2.5?.43:.16;
 float stepRange=quality<.5?3.:quality<1.5?2.28125:quality<2.5?2.9375:14.;
 vec2 u=max(a-dense,0.)/(1.-dense);
 vec2 extent=stepRange*a+(95.-stepRange)*(.81*u*u*u*u*u+.19*u*u*u);
 float snap=quality>2.5?1.:32.;
 vec2 center=floor(clamp(cameraPosition.xz,-28.,28.)*snap+.5)/snap;
 vec2 q=center+sign(position.xy)*extent*vec2(1.,-1.);
 vec2 uv=q/64.+.5;
 vec3 st=texture2D(field,uv).rgb;
 float press=texture2D(trackTex,uv).r-.5019607843;
 float depth=(st.r*.2-.075+press*st.g*.087)*(1.-smoothstep(31.4,32.,max(abs(q.x),abs(q.y))));
 ws=vec3(q.x,depth,q.y);
 gl_Position=projectionMatrix*viewMatrix*vec4(ws,1.);
}
