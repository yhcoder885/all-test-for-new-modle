#!/usr/bin/env python3
"""Decode every frame and the complete soundtrack. No preview data are used."""
from pathlib import Path
import sys, json, hashlib, subprocess as sp, csv, time, math
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"edit"))
from shoot import W,H,FPS,CUTS,OUT,length,info
from acoustics import measure,SR
from argparse import ArgumentParser

def digest(p):
    with p.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()

def verify(path,only):
    w,h,fps,n,pix=info(path)
    first=0 if only is None else CUTS[only][-1]*FPS
    want=length*FPS if only is None else CUTS[only][-2]*FPS
    if (w,h,fps,n)!=(W,H,f"{FPS}/1",want):raise ValueError((w,h,fps,n,want))
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format',
                                   '-of','json',str(path)]))
    v=meta['streams'][0]
    assert v['color_space']=='bt709' and v['color_transfer']=='bt709' and v['color_primaries']=='bt709'
    if only is None:
        audio=meta['streams'][1]
        assert int(audio['sample_rate'])==SR and audio['channels']==2
        assert abs(float(meta['format']['duration'])-length)<.036
    # Check timestamps as well as sample count.  Matroska uses milliseconds.
    packets=sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
               '-show_entries','packet=pts_time','-of','csv=p=0',str(path)]).decode().splitlines()
    pts=np.sort([float(row.split(',')[0]) for row in packets if row.strip() and row[0] in '-0123456789'])
    assert len(pts)==want and np.all(np.diff(pts)>0), 'missing or duplicated timestamps'
    timing=float(np.max(np.abs(pts-np.arange(want)/FPS)))
    assert timing<.0011,(path,'video timestamp error',timing)
    # Image statistics at a constant 3x3 downsample, presentation order.
    sw,sh=640,272
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),
         '-map','0:v:0','-an','-vf',f'scale={sw}:{sh}:flags=area:out_range=pc,format=gray',
         '-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-']
    p=sp.Popen(cmd,stdout=sp.PIPE)
    rows=[]
    last=None;blacks=[];dupes=[];accents=[]
    for k in range(n):
        row=p.stdout.read(sw*sh)
        if len(row)!=sw*sh:raise ValueError(f'Truncated frame {k}')
        f=np.frombuffer(row,'u1').reshape((sh,sw)).astype('f')
        global_frame=first+k
        i=max(i for i,s in enumerate(CUTS) if global_frame>=s[-1]*FPS)
        iscut=global_frame==CUTS[i][-1]*FPS
        delta=0 if last is None else np.sqrt(np.mean((last-f)**2))
        avg=np.mean(f);contrast=np.std(f)
        if avg<2.2:blacks.append(global_frame)
        if last is not None and float(delta)<.04 and not iscut:dupes.append(global_frame)
        rows.append((global_frame,i,round(float(avg),3),round(float(contrast),3),round(float(delta),4),int(iscut),int(f.min()),int(f.max())))
        last=f
    assert p.stdout.read(1)==b'' and p.wait()==0
    a=np.array(rows)
    stats={}
    for i,(tag,_,_,sec,offset) in enumerate(CUTS):
        x=a[a[:,1]==i]
        if len(x)<2:continue
        dq=x[1:,4]
        luma=x[:,2]
        med=float(np.median(dq))
        stats[tag]=dict(frames=len(x),min_luma=round(luma.min(),2),max_luma=round(luma.max(),2),
                        cut_delta=x[0,4],motion_q50=round(med,3),motion_max=round(dq.max(),3))
        for j in range(2,len(x)-2):
            typical=np.median(x[max(1,j-5):min(j+6,len(x)),4])
            if x[j,4]>max(4.6*typical,10.5):accents.append(int(x[j,0]))
    report=dict(name=path.name,bytes=path.stat().st_size,sha256=digest(path),fps=fps,frames=n,dimensions=[w,h],pixel_format=pix,
                max_timing_error_ms=round(timing*1000,5),video_color=[v['color_space'],v.get('color_range'),v['color_transfer']],
                per_shot=stats,inspect_frames=accents,duplicates=dupes,black=blacks)
    if only is None:
        # Decode in the original two channels. AAC padding may run up to 1023 samples.
        abuf=sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',str(path),
                              '-vn','-map','0:a','-f','f32le','-'])
        a=np.frombuffer(abuf,dtype='f').reshape((-1,2))
        assert 0<=len(a)-SR*length<=1024
        assert np.isfinite(a).all()
        meter=measure(path)
        peak=meter['tp']
        dur=round(float(meta['format']['duration']),4)
        report['sound']=dict(codec=audio['codec_name'],stereo=audio['channels']==2,sr=SR,
                            correlation=round(float(np.corrcoef(a.T)[0,1]),3),
                            samples=len(a),duration=dur,**meter)
        if (OUT/'mix.wav').exists():
            master=sp.check_output(['ffmpeg','-v','error','-i',str(OUT/'mix.wav'),'-f','f32le','-'])
            if audio['codec_name']=='flac':
                assert abuf==master,'lossless audio mismatch'
                report['sound']['pcm_bitexact']=True
            else:
                ref=np.frombuffer(master,dtype='f')
                out=a[:SR*length].reshape(-1)
                # Check sample alignment for every second including after the
                # cross to the underwater low-pass and the final attenuation.
                r=ref.reshape(-1,SR*2).astype('d')
                z=out.reshape(-1,SR*2).astype('d')
                sim=(r*z).sum(1)/np.sqrt((r*r).sum(1)*(z*z).sum(1))
                assert float(sim.min())>.95,('audio sync',int(np.argmin(sim)),sim.min())
                report['sound']['min_secondsim']=round(float(sim.min()),6)
    d=OUT/"qc"
    d.mkdir(exist_ok=True,parents=True)
    (d/(path.name+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    with (d/(path.name+'.csv')).open('w',newline='') as f:
        c=csv.writer(f)
        c.writerow(('frame','cut','luma','deviation','rmsdiff','iscut','min','max'))
        c.writerows(rows)
    print(json.dumps({k:val for k,val in report.items() if k!='per_shot'},ensure_ascii=False),flush=True)
    if only is None:
        assert -19.2<=meter['lufs']<=-14.2 and peak<0,report['sound']
        assert not any(7<r<2305 for r in blacks),blacks
    return report

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--shot',type=int,help='single video-only shot index 0–18')
    ap.add_argument('files',type=Path,nargs='*')
    a=ap.parse_args()
    for f in a.files or [OUT/'Hollow-Weather.mp4',OUT/'Hollow-Weather-444.mkv']:
        verify(f.resolve(),a.shot)
