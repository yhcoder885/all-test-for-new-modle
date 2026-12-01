#!/usr/bin/env python3
"""Read the original Hips translation directly from binary GLTF, not the web HUD."""
import argparse, hashlib, json, math, mmap, struct
from pathlib import Path
import numpy as np

CLIP="Suzu V8 | 07_Run"
def affine(n):
    if "matrix" in n: return np.asarray(n["matrix"],dtype=np.float64).reshape((4,4),order="F")
    x,y,z,w=n.get("rotation",[0,0,0,1])
    a=np.eye(4,dtype=np.float64)
    a[:3,:3]=np.asarray([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]) @ np.diag(n.get("scale",[1,1,1]))
    a[:3,3]=n.get("translation",[0,0,0])
    return a
def examine(fn,proof):
    with fn.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
        magic,ver,sz=struct.unpack_from("<III",b);assert magic==0x46546c67 and ver==2 and sz==len(b)
        n,c=struct.unpack_from("<II",b,12);assert c==0x4e4f534a
        G=json.loads(b[20:20+n]);s,c=struct.unpack_from("<II",b,20+n);assert c==0x004e4942
        B=28+n;assert B+s==len(b)
        nodes=G["nodes"];par={child:j for j,node in enumerate(nodes) for child in node.get("children",[])}
        i=next(j for j,node in enumerate(nodes) if node.get("name")=="J_Bip_C_Hips")
        clip=next(a for a in G["animations"] if a["name"]==CLIP)
        tar=[d for d in clip["channels"] if d["target"]["node"]==i and d["target"]["path"]=="translation"];assert len(tar)==1
        sampler=clip["samplers"][tar[0]["sampler"]];assert sampler.get("interpolation","LINEAR")=="LINEAR"
        def arr(anc,k):
            a=G["accessors"][sampler[anc]];v=G["bufferViews"][a["bufferView"]];assert not a.get("sparse") and a["componentType"]==5126
            return np.ndarray((a["count"],k),buffer=b,dtype="<f4",offset=B+v.get("byteOffset",0)+a.get("byteOffset",0),strides=(v.get("byteStride",4*k),4)).copy()
        tm=arr("input",1).ravel();xs=arr("output",3); assert len(tm)==len(xs) and np.all(np.diff(tm)>0)
        ancestors=[];j=par.get(i)
        while j is not None:ancestors.append(j);j=par.get(j)
        assert not any(ch["target"]["node"] in ancestors for ch in clip["channels"])
        parent=np.eye(4)
        for j in ancestors[::-1]:parent=parent@affine(nodes[j])
        records={}
        for k in ("r36_same_view_live_ui","reel_zero_based_frame_25"):
            s=proof["observed"][k];t=s["time"]
            ix=int(np.clip(np.searchsorted(tm.astype(np.float64),t,side="right")-1,0,len(tm)-2))
            dt=float(tm[ix+1])-float(tm[ix]);v=parent[:3,:3]@((xs[ix+1].astype(np.float64)-xs[ix].astype(np.float64))/dt)
            m=math.hypot(v[0],v[2]);assert abs(m-s["speedMps"])<1e-9 and format(m,".2f")==s["hud"]
            records[k]={"time":t,"original_native_sample_pair":[ix,ix+1],"interval":[float(tm[ix]),float(tm[ix+1])],
                        "mps":m,"hud":s["hud"],"world_ground_vector":v[[0,2]].tolist()}
        return {"modelSha256":hashlib.sha256(b).hexdigest(),"unchanged_track_bytes_sha256":hashlib.sha256(tm.tobytes()+xs.tobytes()).hexdigest(),
                "ancestors":[nodes[j]["name"] for j in ancestors],"native_root_samples":len(tm),"observed":records}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--before",type=Path,required=True);p.add_argument("--after",type=Path,required=True)
    p.add_argument("--before-web",type=Path,required=True);p.add_argument("--after-web",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    src=[]
    for glb,report in ((a.before,a.before_web),(a.after,a.after_web)):
        r=json.loads(report.read_text()); q=examine(glb,r);assert q["modelSha256"]==r["modelSha256"];src.append(q)
    assert src[0]["unchanged_track_bytes_sha256"]==src[1]["unchanged_track_bytes_sha256"]
    assert src[0]["observed"]==src[1]["observed"]
    out={"scope":"Independently parsed float32 keys plus unanimated ancestor basis. Model file only; no viewer velocity algorithm imported.","records":src}
    a.out.write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(src[0]["observed"],indent=2))
if __name__=="__main__":main()
