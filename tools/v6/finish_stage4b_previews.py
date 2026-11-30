"""Encode only a complete verified true 12s Stage 4B turntable and attest outputs."""
from __future__ import annotations
import argparse,hashlib,json,math,struct,subprocess
from fractions import Fraction
from pathlib import Path
from statistics import median
import numpy as np
from PIL import Image

SIG='c487e99304f3b11984d174fd52b34f91342eed2b574c74e167e94b232ba8e603'
W,H,FPS,N=1920,1080,30,360
VUI='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'

def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def execute(*cmd):return subprocess.check_output(cmd)
def safe(cmd):subprocess.run(cmd,check=True)
def info(path,*args):
    return json.loads(execute('ffprobe','-v','error',*args,'-of','json',str(path)))

def manifest(path):
    c=json.loads(path.read_text());n=c['samples']
    assert not c['scout'] and c['source_g_sha256']==SIG and (c['frames'],c['width'],c['height'],c['fps'])==(N,W,H,FPS)
    assert len(n)==N and len({x['sha256']for x in n})==N and len({x['held_pose_sha256']for x in n})==1
    for u,x in enumerate(n):
        assert x['frame']==u and x['camera_rotation_degrees']==u
        cx,cy,cz=x['camera_xyz_glTF']
        measured=math.degrees(math.atan2(-(cx-.021),-cz))%360
        assert abs((measured-u+180)%360-180)<1e-6
        assert abs(math.hypot(cx-.021,cz)-5.5*math.cos(math.radians(2.2)))<1e-6
        assert abs(cy-(.818+5.5*math.sin(math.radians(2.2))))<1e-6
        p=path.parent/f'frames/turn_{u:04}.png'
        assert p==path.parent/x['file'] and sha(p)==x['sha256'] and p.stat().st_size==x['bytes']
        with Image.open(p)as im:assert im.size==(W,H)
    return c

def decode(path):
    j=info(path,'-show_streams','-count_frames','-show_format')['streams']
    assert len(j)==1
    v=j[0]
    for k,x in {'codec_name':'h264','profile':'High','pix_fmt':'yuv420p','color_range':'tv',
                'color_space':'bt709','color_primaries':'bt709','color_transfer':'bt709',
                'width':W,'height':H,'nb_read_frames':str(N),'avg_frame_rate':'30/1'}.items():
        assert v.get(k)==x,(k,v.get(k),x)
    tb=Fraction(v['time_base'])
    assert v.get('duration_ts')*tb==Fraction(N,FPS)
    q=info(path,'-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp,duration')['frames']
    assert len(q)==N
    for i,a in enumerate(q):
        assert Fraction(a['best_effort_timestamp'])*tb==Fraction(i,FPS)
        assert Fraction(a['duration'])*tb==Fraction(1,FPS)
    with path.open('rb') as f:
        n,tag=struct.unpack('>I4s',f.read(8)); assert tag==b'ftyp'
        f.seek(n);n,tag=struct.unpack('>I4s',f.read(8)); assert tag==b'moov'
    out=execute('ffmpeg','-v','error','-xerror','-i',str(path),'-an','-vf','scale=320:180:flags=area','-pix_fmt','rgb24',
                '-f','rawvideo','-')
    a=np.frombuffer(out,dtype=np.uint8).reshape(N,180,320,3)
    signs={hashlib.sha256(i.tobytes()).hexdigest()for i in a}
    assert len(signs)==N
    signed=a.astype(np.int16)
    dif=np.abs(signed[1:]-signed[:-1]).mean(axis=(1,2,3))
    seam=float(np.abs(signed[-1]-signed[0]).mean())
    middle=median(dif.tolist())
    assert dif.min()>.02 and .25*middle<seam<max(1.1*dif.max(),2.5*middle)
    return {'sha256':sha(path),'bytes':path.stat().st_size,'all_frame_pts_exact':True,'exact_duration_s':'12/1',
        'optical_frames_unique':len(signs),'matrix':'BT.709 limited range','h264_profile':'High','width':W,'height':H,
        'fps':FPS,'frames':N,'audio_tracks':0,'faststart':True,
        'real_frame_MAD':{'min':float(dif.min()),'median':middle,'max':float(dif.max()),'last_to_first':seam}}

def main(q):
    c=manifest(q.capture);dest=q.destination;dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise ValueError(f'Already staged {dest}')
    tmp=dest.with_suffix('.pending.mp4')
    safe(['ffmpeg','-hide_banner','-v','error','-xerror','-framerate',str(FPS),'-i',
        str(q.capture.parent/'frames/turn_%04d.png'),'-frames:v',str(N),
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264',
        '-preset','slow','-crf','16','-profile:v','high','-color_range','tv','-colorspace','bt709',
        '-color_primaries','bt709','-color_trc','bt709','-bsf:v',VUI,'-movflags','+faststart+write_colr',str(tmp)])
    result=decode(tmp);tmp.replace(dest)
    print(json.dumps(result,indent=2))
    q.out_manifest.write_text(json.dumps({'source_g_sha256':SIG,'capture':sha(q.capture),
       'actual_held_pose_sha256':c['samples'][0]['held_pose_sha256'],'video':result},indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--capture',type=Path,required=True);p.add_argument('--destination',type=Path,required=True)
    p.add_argument('--out-manifest',type=Path,required=True)
    main(p.parse_args())
