/** Exact authored PNG8 byte container with 16-bit RGB texels. No color conversion, PNG display APIs or BVH. */
const F=Math.fround;
export async function decodeNativePNG(bytes,rows){
 const q=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(q.getUint32(0)!==0x89504e47||q.getUint32(4)!==0x0d0a1a0a)throw Error('not PNG');
 const chunks=[];let W=0,H=0;
 for(let i=8;i+12<=bytes.length;){const n=q.getUint32(i),type=q.getUint32(i+4);if(i+12+n>bytes.length)throw Error('truncated PNG');
  if(type===0x49484452){W=q.getUint32(i+8);H=q.getUint32(i+12);if(n!==13||W!==1728||H!==rows||bytes[i+16]!==16||bytes[i+17]!==2||bytes[i+18]||bytes[i+19]||bytes[i+20])throw Error('needs noninterlaced raw RGB16');}
  if(type===0x49444154)chunks.push(bytes.subarray(i+8,i+8+n));
  if(type===0x49454e44)break;i+=n+12;
 }
 const input=new Blob(chunks).stream().pipeThrough(new DecompressionStream('deflate'));const r=input.getReader(),rowBytes=W*6,L=H*(rowBytes+1),S=new Uint8Array(L);let offset=0;
 for(;;){const z=await r.read();if(z.done)break;if(offset+z.value.length>L)throw Error('PNG overflow');S.set(z.value,offset);offset+=z.value.length;}
 if(offset!==L)throw Error('PNG wrong raw length');
 const out=new Uint16Array(W*H*3);let a=new Uint8Array(rowBytes),b=new Uint8Array(rowBytes);
 for(let y=0,o=0;y<H;y++){
  const s0=y*(rowBytes+1),k=S[s0];if(k>4)throw Error('PNG bad filter');
  for(let x=0;x<rowBytes;x++){
   const l=x>=6?a[x-6]:0,u=b[x],d=x>=6?b[x-6]:0;let p=0;
   if(k===1)p=l;else if(k===2)p=u;else if(k===3)p=(l+u)>>>1;else if(k===4){const f0=Math.abs(u-d),f1=Math.abs(l-d),f2=Math.abs(l+u-2*d);p=f0<=f1&&f0<=f2?l:f1<=f2?u:d;}
   a[x]=S[s0+1+x]+p;
  }
  for(let x=0;x<rowBytes;x+=2)out[o++]=(a[x]<<8)|a[x+1];const tmp=b;b=a;a=tmp;
 }
 return out;
}
function unit(x,y,z){const v=Math.sqrt(x*x+y*y+z*z);return v>1e-18?[x/v,y/v,z/v]:[0,0,0];}
function floatUnit(x,y,z){
 const k=F(Math.sqrt(F(F(F(x*x)+F(y*y))+F(z*z))));
 if(k<=1e-18)return [0,0,0];const n=F(1/k);return[F(x*n),F(y*n),F(z*n)];
}
function fDot(a,b){return F(F(F(a[0]*b[0])+F(a[1]*b[1]))+F(a[2]*b[2]));}
function approximateCornerAngle(x){
 const f=Math.min(1,Math.abs(x)),v=F(1-F(1-f));
 const p=F(1.5707963267+F(v*F(-.213300989+F(v*F(.077980478+F(v*-.02164095))))));
 const a=F(F(Math.sqrt(F(1-v)))*p);return x<0?F(Math.PI-a):a;
}
export function buildNativePhase(texels,frame,contract,shape, options={}){
 const grid=new Float32Array(1728*3),n=3*1728,off=frame*n;
 for(let j=0;j<n;j++){const k=j%3;grid[j]=F(F(F(texels[off+j]/65535)*contract.span[k])+contract.lo[k]);}
 const native={};
 for(const [role,m] of Object.entries(shape)){
  let P=new Float32Array(m.vertices*3);const h=m.anchor;
  if(role==='0'||role==='3'){const st=role==='0'?0:1344*3;P.set(grid.subarray(st,st+P.length));}
  else if(h){
   const C=192;
   for(let j=0;j<m.vertices;j++){
    const c=h.column[j],r=h.segment[j],o=h.origin[j],i0=3*(r*C+c),i1=3*((r+1)*C+c),i=3*(o*C+c),l1=3*(r*C+(c+1)%C),l2=3*((r+1)*C+(c+1)%C),r1=3*(r*C+(c+C-1)%C),r2=3*((r+1)*C+(c+C-1)%C),q=3*j;
    const z=unit(grid[i1]-grid[i0],grid[i1+1]-grid[i0+1],grid[i1+2]-grid[i0+2]);
    const t=[0,1,2].map(k=>grid[l1+k]-grid[r1+k]+grid[l2+k]-grid[r2+k]);const p=t[0]*z[0]+t[1]*z[1]+t[2]*z[2];const x=unit(t[0]-p*z[0],t[1]-p*z[1],t[2]-p*z[2]);
    const y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]];
    for(let k=0;k<3;k++)P[q+k]=grid[i+k]+x[k]*h.offset[q]+y[k]*h.offset[q+1]+z[k]*h.offset[q+2];
   }
  } else throw Error('no native rule for '+role);
  const N=new Float32Array(P.length);const cs=m.corners;let c=0;
  for(const s of m.face_vertex_counts){
   let a=cs[c+s-1]*3,x=0,y=0,z=0;
   for(let k=0;k<s;k++){
    const b=cs[c+k]*3;x=F(x+F(F(P[a+1]-P[b+1])*F(P[a+2]+P[b+2])));y=F(y+F(F(P[a+2]-P[b+2])*F(P[a]+P[b])));z=F(z+F(F(P[a]-P[b])*F(P[a+1]+P[b+1])));a=b;
   }
   const norm=floatUnit(x,y,z);if(norm.every(k=>k===0))norm[2]=1;
   for(let k=0;k<s;k++){
    const b=cs[c+k]*3,p=cs[c+(k+s-1)%s]*3,n=cs[c+(k+1)%s]*3;
    const r0=floatUnit(F(P[p]-P[b]),F(P[p+1]-P[b+1]),F(P[p+2]-P[b+2]));const r1=floatUnit(F(P[n]-P[b]),F(P[n+1]-P[b+1]),F(P[n+2]-P[b+2]));const w=approximateCornerAngle(fDot(r0,r1));
    for(let j=0;j<3;j++)N[b+j]=F(N[b+j]+F(norm[j]*w));
   }
   c+=s;
  }
  for(let j=0;j<N.length;j+=3){const p=floatUnit(N[j],N[j+1],N[j+2]);N[j]=p[0];N[j+1]=p[1];N[j+2]=p[2];if(!options.nativeAxes){const v=P[j+1],w=N[j+1];P[j+1]=P[j+2];P[j+2]=-v;N[j+1]=N[j+2];N[j+2]=-w;}}
  native[role]={P,N};
 }
 return native;
}
