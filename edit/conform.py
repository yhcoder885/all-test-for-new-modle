#!/usr/bin/env python3
"""Independently grade each verified negative, then join without re-encoding.
I/O deliberately uses files so print tests, regrading and remixes are cheap.
"""
from shoot import ROOT, OUT, FPS, W, H, CUTS, date, sha, length, match, info, setting
from pathlib import Path
import os, subprocess as sp, time, json, argparse

FF=['ffmpeg','-nostdin','-y','-v','error','-threads','1','-filter_threads','1']
VIDEO=['-color_range','tv','-color_trc','bt709','-color_primaries','bt709','-colorspace','bt709']
TAGS=['-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',*VIDEO]
TITLE='天低处 · Hollow Weather'
# Revision describes the graded pixel data, independent of remuxing.
PIXEL_REVISION='BT709-scope-v1'
PROFILES={'view':('yuv420p','13.8','medium'),'archive':('yuv444p10le','10','fast')}
def emit(s,a):
    name,unit,shot,sec,when=s
    src=OUT/a.roll/(name+'.mkv')
    record=json.loads(src.with_suffix('.json').read_text())
    take=record['spec']
    w,h=take['size']
    n=take['frames']
    fps=take['fps']
    if record['bytes']!=src.stat().st_size or [n,take['start']]!=[sec*fps,0]:
        raise ValueError(f"Incomplete negative {name}")
    if a.roll=='shots' and (take['quality']<setting(name) or (w,h,fps)!=(W,H,FPS)):
        raise ValueError("Production conform needs full-size, full-quality render.")
    d=OUT/a.dest
    d.mkdir(parents=True,exist_ok=True)
    f=d/(name+'.json')
    targets={
        k:d/(name+'.'+k+'.mp4') for k in ('view','archive') if k=='view' or not a.only_view
    }
    spec=dict(take=record,print_sha=sha(ROOT/'build'/'print'),encoder=PIXEL_REVISION,
              profiles=[k for k in targets])
    if not a.force and f.exists() and all(t.exists() for t in targets.values()):
        prev=json.loads(f.read_text())
        if prev['spec']==spec and all(t.stat().st_size==prev['sizes'][k] for k,t in targets.items()):
            print(date(),name,'print verified, skipping',flush=True)
            return
    st=time.monotonic()
    print(date(),'grade',name,n,'frames',flush=True)
    decode=FF+['-i',str(src),'-an','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-']
    photo=[str(ROOT/'build'/'print'),str(w),str(h),str(CUTS.index(s)),str(fps)]
    encode=FF+['-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-framerate',str(fps),'-i','pipe:0']
    for k,t in targets.items():
        pix,q,preset=PROFILES[k]
        vf='scale=flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,format='+pix
        encode+=['-map','0:v:0','-vf',vf,'-c:v','libx264','-pix_fmt',pix,'-preset',preset,'-threads',str(a.threads),
               '-crf',q,'-g',str(fps*2),'-x264-params','aq-mode=3:aq-strength=0.9:deblock=-1,-1:open-gop=0',
               '-video_track_timescale',str(fps*1000),'-an',*TAGS,'-metadata',f'title={name}','-movflags','+faststart',
               str(t.with_suffix('.tmp.mp4'))]
    with (d/(name+'.log')).open('w') as log:
        env=dict(os.environ,OMP_NUM_THREADS=str(a.threads),OMP_WAIT_POLICY="PASSIVE")
        dec=sp.Popen(decode,stdout=sp.PIPE,stderr=log)
        grade=sp.Popen(photo,stdin=dec.stdout,stdout=sp.PIPE,stderr=log,env=env)
        dec.stdout.close()
        enc=sp.Popen(encode,stdin=grade.stdout,stderr=log)
        grade.stdout.close()
        errors=[enc.wait(),grade.wait(),dec.wait()]
        if any(errors):raise RuntimeError((name,errors,log.name))
    sizes={}
    for k,t in targets.items():
        tmp=t.with_suffix('.tmp.mp4')
        actual=info(tmp)
        expected=(w,h,f'{fps}/1',n,PROFILES[k][0])
        if actual!=expected:raise ValueError((tmp,actual,expected))
        tmp.replace(t)
        sizes[k]=t.stat().st_size
    elapsed=time.monotonic()-st
    f.write_text(json.dumps(dict(spec=spec,sizes=sizes,seconds=round(elapsed,2)),indent=2))
    print(date(),'graded',name,round(elapsed/n,3),'s/f',flush=True)

def join(a):
    d=OUT/a.dest
    if not (OUT/'mix.wav').is_file():
        raise FileNotFoundError("First run python3 edit/mix.py")
    for profile in ('view','archive'):
        if a.only_view and profile=='archive':continue
        script=d/(profile+'.ffconcat')
        lines=['ffconcat version 1.0\n']
        for name,unit,shot,sec,when in CUTS:
            file=d/f'{name}.{profile}.mp4'
            meta=json.loads((d/(name+'.json')).read_text())
            w,h=meta['spec']['take']['spec']['size']
            fps=meta['spec']['take']['spec']['fps']
            if file.stat().st_size!=meta['sizes'][profile]:
                raise ValueError(f"Changed shot '{file}'")
            if a.roll=='shots' and ((w,h,fps)!=(W,H,FPS) or meta['spec']['take']['spec']['quality']<setting(name)):
                raise ValueError(f"{name}: unexpected preview file")
            if meta['spec']['print_sha']!=sha(ROOT/'build'/'print'):raise ValueError(f"{name} uses a different print")
            lines.append(f"file '{file.name}'\nduration {sec}\n")
        script.write_text(''.join(lines))
        base=OUT/('Hollow-Weather' if a.roll=='shots' else 'Hollow-Weather-'+a.roll)
        common=FF+['-f','concat','-safe','1','-i',str(script),'-i',str(OUT/'mix.wav'),
                    '-map','0:v:0','-map','1:a:0','-c:v','copy',*TAGS,'-metadata','title='+TITLE,
                    '-metadata:s:a:0','language=und','-metadata:s:a:0','title=Stereo · Effects']
        if profile=='archive':
            output=base.with_name(base.name+'-444.mkv')
            cmd=common+['-c:a','flac','-compression_level','6']
        else:
            output=base.with_suffix('.mp4')
            cmd=common+['-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart',
                        '-video_track_timescale',str(fps*1000)]
        tmp=output.with_name(output.stem+'.pending'+output.suffix)
        sp.run(cmd+[str(tmp)],check=True)
        test=info(tmp)
        if test!=(w,h,f'{fps}/1',fps*length,PROFILES[profile][0]):raise ValueError(test)
        tmp.replace(output)
        print(date(),output,output.stat().st_size,flush=True)

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('shots',nargs='*',help='Print a range or omit to print and join all shots.')
    a.add_argument('--roll',default='shots')
    a.add_argument('--dest')
    a.add_argument('--only-view',action='store_true',help='Skip 10-bit 4:4:4 archival encode.')
    a.add_argument('--force',action='store_true')
    a.add_argument('--join',action='store_true',help='Only join finished shots and sound.')
    a.add_argument('--threads',type=int,default=1)
    args=a.parse_args()
    args.dest=args.dest or ('print' if args.roll=='shots' else 'print-'+args.roll)
    if not args.join:
        for s in match(args.shots):emit(s,args)
    if args.join or not args.shots:join(args)
if __name__=='__main__':main()
