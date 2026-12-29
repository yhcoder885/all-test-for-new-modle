// 云杉的鳞状树皮。细胞边界被纵向纤维扯开，裂缝两侧有高低不同的翘皮。
// 纹理在本机一次生成。RG 存凸起沿两轴的坡度，B 存相对高度，A 存每片的底色。
function spruceScales(){
  const n=256,w=20,h=11,len=w*h,rx=[],ry=[],shade=[];
  let seed=563799;
  const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  for(let j=0;j<len;j++){
    rx.push(.063+.874*rnd());ry.push(.088+.841*rnd());shade.push(rnd());
  }
  const pixels=new Uint8Array(n*n*4);
  const map=new Float32Array(n*n);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const i=x+n*y,a=x*tau/n,b=y*tau/n;
    const tear=.113*C(a*3+b*13)+.076*S(a*7-b*21)+.053*C(a*17+b*29);
    const u=w*x/n+.297*S(b*4+a)+.157*S(a*3-b*7)+tear;
    const v=h*y/n+.131*C(a*7+b*3)+.093*S(a*13-b*4)+.052*C(a*22+b*9);
    const l=Math.floor(u),r=Math.floor(v);
    let near=4,second=4,plate=0,other=0;
    for(let k=r-1;k<=r+1;k++)for(let j=l-1;j<=l+1;j++){
      const m=(j+w)%w+w*((k+h)%h);
      const dx=j+rx[m]-u,dy=k+ry[m]-v;
      const d=dx*dx+dy*dy;
      if(d<near){second=near;other=plate;near=d;plate=m;}
      else if(d<second){second=d;other=m;}
    }
    const color=shade[plate];
    const separation=Math.sqrt(second)-Math.sqrt(near);
    const open=clamp(separation/(.071+.186*shade[other]+.111*color));
    const bridge=.182+.624*color*shade[other];
    const split=bridge+(1.-bridge)*open;
    const lifted=.49+.364*color+.14*tear;
    map[i]=clamp(lifted*split+.179*open*(1.-open));
    pixels[i*4+2]=Math.round(255*map[i]);
    pixels[i*4+3]=Math.round(255*color);
  }
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const k=x+y*n;
    const dx=map[(x+n-1)%n+y*n]-map[(x+1)%n+y*n];
    const dy=map[(y+n-1)%n*n+x]-map[(y+1)%n*n+x];
    pixels[4*k]=Math.round(127.5+137*dx);
    pixels[4*k+1]=Math.round(127.5+114*dy);
  }
  const texture=new T.DataTexture(pixels,n,n,T.RGBAFormat);
  texture.generateMipmaps=true;
  texture.wrapS=texture.wrapT=T.RepeatWrapping;
  texture.magFilter=T.LinearFilter;
  texture.minFilter=T.LinearMipmapLinearFilter;
  texture.needsUpdate=true;
  return texture;
}
