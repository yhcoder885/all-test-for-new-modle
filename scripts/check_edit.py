#!/usr/bin/env python3
"""Exercise a relocated MLT session against the final print and stereo reference."""
import hashlib,json,subprocess as sp,os,sys,tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
import argparse
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from shoot import OUT, FPS, CUTS, length,info
from session import GROUPS,pcm
from acoustics import SR

def inspect(path,short=False):
    """Read the timeline, rather than relying on a second hardcoded list of paths."""
    base=path.resolve()
    for row in (base/'checksums.sha256').read_text().splitlines():
        expected,key=row.split('  ',1)
        with (base/key).open('rb') as f:
            assert hashlib.file_digest(f,'sha256').hexdigest()==expected,key
    for stem,n in [('Edit',len(GROUPS)),('Reference',1)]:
        tree=ET.parse(base/(stem+'.mlt'))
        clips=tree.findall('./chain')
        assert len(clips)==len(CUTS)+n
        for clip in clips:
            file=clip.find('property[@name="resource"]').text
            assert (base/file).resolve().is_relative_to(base) and not Path(file).is_absolute()
            assert (base/file).is_file(),file
        pic=tree.find('playlist[@id="picture"]')
        assert len(pic.findall('entry'))==len(CUTS)
        for i,entry in enumerate(pic.findall('entry')):
            assert entry.get('producer')=='vis'+str(i)
            assert [int(entry.get(k)) for k in ('in','out')]==[0,CUTS[i][3]*FPS-1]
    ref=pcm(base/'media/reference.flac')
    assert ref.shape==(SR*length,2)
    total=sum(pcm(base/'media'/(name+'.flac')).astype('d') for name,_,_ in GROUPS)
    residual=float(abs(total-ref).max())
    assert residual<3e-6
    ret={'shots':len(CUTS),'audio_tracks':len(GROUPS),'stem_difference':residual,'samples_per_channel':len(ref)}
    if not short:
        # Preserve the supplied package. Render the validation movie outside it.
        target=OUT/'qc'
        target.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=target) as folder:
            scene=Path(folder)/'replay.mkv'
            log=target/'replay.log'
            cmd=['melt','-silent','-profile',str(base/'profile'),'Edit.mlt','-consumer','avformat:'+str(scene),
                 'vcodec=libx264','threads=1','preset=ultrafast','crf=14','acodec=pcm_s24le',
                 'frequency=48000','channels=2','real_time=-1','width=640','height=272']
            with log.open('w') as f:sp.run(cmd,cwd=base,check=True,stderr=f)
            ret.update(replay(scene,ref,OUT/'Hollow-Weather.mp4'))
    return ret

def video(path):
    # This compact projection is for comparison only. The edit retains full-size media.
    vf='scale=160:68:flags=area:out_range=pc,format=gray'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),
        '-an','-vf',vf,'-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-']
    data=sp.check_output(cmd)
    return np.frombuffer(data,'u1').reshape(-1,68*160)

def replay(scene,ref,release):
    w,h,fps,n,pix=info(scene)
    assert (w,h,fps,n)==(640,272,f'{FPS}/1',length*FPS)
    master=ref.reshape(length,-1).astype('d')
    mix=pcm(scene).reshape(length,-1).astype('d')
    assert master.shape==mix.shape
    by_second=np.sum(master*mix,1)/np.sqrt(np.sum(master**2,1)*np.sum(mix**2,1))
    assert by_second.min()>.9999,('audio replay',by_second.argmin(),by_second.min())
    clip=video(scene)
    movie=video(release)
    assert movie.shape==clip.shape and len(movie)==n
    diff=[]
    for start in range(0,n,FPS):
        d=movie[start:start+FPS].astype('f')-clip[start:start+FPS].astype('f')
        diff.extend(np.mean(abs(d),axis=1))
    diff=np.array(diff)
    assert diff.max()<4.0,('picture replay',diff.argmax(),diff.max())
    return {'replay_audio_min_cosine':float(by_second.min()),'replay_max_frame_mae':float(diff.max()),
            'replay_mean_mae':float(diff.mean()),'replay_frames':len(movie)}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--files-only',action='store_true',help='Skip MLT playback')
    ap.add_argument('folder',nargs='?',type=Path,default=OUT/'Hollow-Weather-Edit')
    cfg=ap.parse_args()
    result=inspect(cfg.folder,cfg.files_only)
    q=OUT/'qc'
    q.mkdir(exist_ok=True,parents=True)
    (q/'edit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result,flush=True)
