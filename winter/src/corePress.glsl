// 网格位移取全局持久层。亚厘米齿纹在像素足迹能够分辨时叠加，缓存边缘连续回到同一只脚的全局层。
uniform sampler2D soleFine,soleLinks;
uniform float soleCount;
void pressedDetail(vec2 q,float footprint,inout float sampleDepth,inout vec2 slope){
 float k=1.-smoothstep(.0026,.0118,footprint);
 k*=1.-smoothstep(3.17,4.32,distance(cameraPosition.xz,q));
 if(k<.001||max(abs(q.x),abs(q.y))>31.8)return;
 vec2 org=floor(q);
 vec3 ref=texture2D(soleLinks,(org+32.5)/64.).rgb;
 if(ref.b<.65)return;
 vec2 st=q-org;
 vec2 px=st*soleCount;
 float edge=min(min(px.x,px.y),min(soleCount-px.x,soleCount-px.y));
 k*=smoothstep(.48,2.3,edge);
 vec2 uv=(floor(ref.rg*255.+.5)+st)/12.;
 float micro=texture2D(soleFine,uv).r-128./255.;
 if(abs(micro)+abs(sampleDepth)<.002)return;
 vec2 b=vec2(1./(soleCount*12.),0.);
 vec2 local=vec2(texture2D(soleFine,uv+b.xy).r-texture2D(soleFine,uv-b.xy).r,
                 texture2D(soleFine,uv+b.yx).r-texture2D(soleFine,uv-b.yx).r);
 float ridge=smoothstep(.017,.115,abs(micro));
 slope=mix(slope,slope*.39+local*(soleCount*.0177),ridge*k);
 sampleDepth=mix(sampleDepth,micro,k);
}
