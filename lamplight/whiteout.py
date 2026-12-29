"""Protect the final snow veil when the long two-pass encode spends its
last bits on the turbulent part of the storm. Keep every earlier packet.
The tail comes from the graded master at the same timecode.
"""
from pathlib import Path
import json
import subprocess as sp
import tempfile
import os

BASE=Path('out/Lamplight-V6')
source=BASE.with_suffix('.mp4')
screen=Path(str(BASE)+'-Screening.mp4')
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts_time,flags','-of','json',path]))['packets']
def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y',*args],check=True)
def payload(path):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',path,
        '-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'])

def finish():
    count=2442
    packets=probe(screen)
    assert len(packets)==count
    # Use the last closed group of pictures with at least 14 frames.
    cut=max(i for i,p in enumerate(packets) if 'K' in p['flags'] and i<=count-14)
    assert round(float(packets[cut]['pts_time'])*60)==cut
    assert 14<=count-cut<=135
    at=f'{cut/60:.9f}'
    print('Fine-grain tail from frame',cut,'through',count-1,flush=True)
    with tempfile.TemporaryDirectory(dir=screen.parent) as work:
        path=Path(work)
        head,tail=path/'head.mp4',path/'tail.mp4'
        ff('-i',screen,'-map','0:v:0','-frames:v',str(cut),'-c:v','copy',head)
        ff('-threads','1','-ss',at,'-i',source,'-map','0:v:0','-frames:v',str(count-cut),
           '-filter_threads','1','-c:v','libx264','-preset','slow','-threads:v','2',
           '-g','120','-pix_fmt','yuv420p','-tune','film','-color_primaries','bt709',
           '-color_trc','bt709','-colorspace','bt709','-crf','9',
           '-x264-params','aq-mode=3:aq-strength=0.76:psy-rd=1.12,0.18:qcomp=0.75:ref=4:bframes=4:rc-lookahead=62:no-fast-pskip=1',
           tail)
        assert len(probe(head))==cut and len(probe(tail))==count-cut
        group=path/'join.ffconcat'
        group.write_text('ffconcat version 1.0\nfile head.mp4\nduration '+at+'\nfile tail.mp4\n')
        new=path/'view.mp4'
        ff('-f','concat','-safe','0','-i',group,'-i',source,
           '-map','0:v:0','-map','1:a:0','-map_metadata','1','-c','copy',
           '-video_track_timescale','15360','-movflags','+faststart',new)
        assert payload(source)==payload(new)
        pts=sorted(float(p['pts_time']) for p in probe(new))
        assert len(pts)==count and max(abs(i/60-p) for i,p in enumerate(pts))<1e-6
        print('Reassembled',new.stat().st_size,'bytes, timestamps and audio payload verified',flush=True)
        os.replace(new,screen)
if __name__=='__main__':
    finish()

