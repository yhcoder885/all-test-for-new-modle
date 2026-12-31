#!/usr/bin/env python3
"""Shot-negative recorder. The native renderer writes RGB bytes to stdout.
No image assets are loaded. Keep every completed shot until the film is approved.
"""
import argparse, json, os, shutil, subprocess as sp, sys, time, hashlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("FILM_OUT", ROOT / "out")).resolve()
FPS = 30
W, H = 1920, 816
ROLL = [
    ("fen", [4,4,3,6,4]),
    ("hollow", [3,5,6,4,3]),
    ("breaker", [2,5,5,3,2]),
    ("deep", [2,5,4,8]),
]
CUTS=[]
length=0
for chapter, durations in ROLL:
    for j, seconds in enumerate(durations):
        CUTS.append((f"{len(CUTS):02d}-{chapter}{j}", chapter,j,seconds,length))
        length += seconds
assert length == 78 and len(CUTS)==19

def date():
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
def sha(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def info(file):
    probe=['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries',
           'stream=width,height,r_frame_rate,nb_read_packets,pix_fmt','-of','json',str(file)]
    v=json.loads(sp.check_output(probe))["streams"][0]
    return v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_packets']),v['pix_fmt']

def match(filters):
    if not filters:
        yield from CUTS
        return
    chosen=set()
    for what in filters:
        got=[s for i,s in enumerate(CUTS) if what in {str(i),s[0],s[0][:2],s[1],s[0][3:]}]
        if not got: raise ValueError("Unknown shot: "+what)
        for spec in got:
            if spec[0] not in chosen:
                chosen.add(spec[0])
                yield spec

# These focus pulls, wing beats and water reflections benefit from more pupil samples.
# A forced --quality overrides this choice on an independent roll.
DENSE = {'02-fen2', '08-hollow3', '17-deep2', '18-deep3'}
def setting(tag):
    return 2 if tag in DENSE else 1

def record(s, args):
    tag, unit, shot, sec, offset = s
    quality=setting(tag) if args.quality is None else args.quality
    d=OUT/args.roll
    d.mkdir(exist_ok=True,parents=True)
    name=d/(tag+'.mkv')
    side=d/(tag+'.json')
    tmp=d/(tag+'.partial.mkv')
    exe=Path(args.bin_dir)/unit
    dst=d/'tools'/unit
    dst.parent.mkdir(exist_ok=True)
    # Freeze the executable used by this shot so an unrelated incremental
    # build cannot alter a live render half-way through.
    if not dst.is_file() or sha(exe)!=sha(dst):
        scratch=dst.with_suffix(".ready")
        shutil.copy2(exe,scratch)
        scratch.replace(dst)
    f0 = args.first
    n = args.frames or (args.fps*sec-f0)
    if n <= 0 or n+f0>sec*args.fps or f0<0: raise ValueError("Invalid frame range")
    w,h=args.size
    expected=(w,h,f"{args.fps}/1",n,'gbrp')
    spec=dict(size=[w,h],fps=args.fps,start=f0,frames=n,quality=quality,
              source={str(p.relative_to(ROOT)):sha(p) for p in sorted([*(ROOT/'src'/unit).glob('*'), *((ROOT/'src/shared').glob('*') if unit in {'deep','fen'} else [])]) if p.is_file() and p.suffix in {'.hpp','.h','.inl','.inc','.cpp'}},
              name=tag,offset=offset)
    if not args.force and side.exists() and name.exists():
        meta=json.loads(side.read_text())
        old=meta['spec'].copy()
        old['source']={p:h for p,h in old['source'].items() if Path(p).suffix in {'.hpp','.h','.inl','.inc','.cpp'}}
        if old==spec and meta['bytes']==name.stat().st_size and info(name)==expected:
            print(date(),tag,'resume: verified',flush=True)
            return
        sys.exit(f"Different version of {tag} exists in {d}. Choose --force or another --roll.")
    now=time.monotonic()
    cmd=[str(dst),str(shot),str(f0),str(f0+n),str(w),str(h),str(args.fps),str(quality)]
    # Lossless 4:4:4 keeps subpixel saturated droplets and fog gradations.
    encode=['ffmpeg','-nostdin','-y','-v','error','-threads','1','-filter_threads','1',
            '-f','rawvideo','-s:v',f'{w}x{h}','-pix_fmt','rgb24','-r',str(args.fps),'-i','pipe:0',
            '-an','-c:v','libx264rgb','-qp','0','-threads','1','-preset','ultrafast','-g',str(args.fps),
            '-pix_fmt','rgb24','-metadata',f'title={tag}',str(tmp)]
    env=dict(os.environ,OMP_NUM_THREADS=str(args.threads),OMP_THREAD_LIMIT=str(args.threads),
             OMP_WAIT_POLICY="PASSIVE",OMP_DYNAMIC="FALSE")
    for option in ('HOLLOW_LOOK','HOLLOW_TEST','HOLLOW_STEP'):
        env.pop(option,None)
    print(date(),f"start {tag} {n}f at {w}x{h}",flush=True)
    with (d/(tag+'.log')).open('w') as log:
        proc=sp.Popen(cmd,env=env,stdout=sp.PIPE,stderr=log)
        try:
            enc=sp.Popen(encode,stdin=proc.stdout,stderr=log)
            proc.stdout.close()
            code=enc.wait()
            if proc.wait()!=0 or code:
                raise RuntimeError(f"failed {tag}. Read {log.name}")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    runtime=time.monotonic()-now
    observed=info(tmp)
    if observed!=expected: raise RuntimeError((tag,observed,expected))
    tmp.replace(name)
    stat=dict(spec=spec,exe=sha(dst),bytes=name.stat().st_size,seconds=round(runtime,3),date=date())
    side.write_text(json.dumps(stat,indent=2,sort_keys=True)+'\n')
    print(date(),f"done  {tag} {runtime:.1f}s {runtime/n:.3f}s/f {stat['bytes']/1e6:.1f} MB",flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('shots',nargs='*',help='IDs, chapters or names. Default renders all.')
    p.add_argument('--list',action='store_true')
    p.add_argument('--force',action='store_true')
    p.add_argument('--previews',action='store_true',help='Reduced size, 8 fps, separate roll')
    p.add_argument('--size',nargs=2,type=int)
    p.add_argument('--roll')
    p.add_argument('--fps',type=int)
    p.add_argument('--first',type=int,default=0,help='first frame relative to shot')
    p.add_argument('--frames',type=int)
    p.add_argument('--threads',type=int,default=max(1,int(os.getenv('FILM_THREADS','2'))))
    p.add_argument('--bin-dir',default=str(ROOT/'build'))
    p.add_argument('--quality',type=int)
    a=p.parse_args()
    a.size=a.size or ((640,272) if a.previews else (W,H))
    a.fps=a.fps or (8 if a.previews else FPS)
    if a.quality is None and a.previews: a.quality=0
    a.roll=a.roll or ('rushes' if a.previews else 'shots')
    if (a.first or a.frames) and a.roll=='shots': p.error('Give --roll a test name for partial shots')
    if a.list:
        for name,unit,shot,sec,start in match(a.shots):
            print(f"{name:14} {start:2}s  {start*a.fps:4}–{(start+sec)*a.fps-1:4}    {sec*a.fps:3} frames")
        return
    for s in match(a.shots): record(s,a)
if __name__=='__main__':main()
