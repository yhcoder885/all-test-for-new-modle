#!/usr/bin/env python3
"""Generate a portable Shotcut session and EDL from the actual print.
The premaster layers receive the exact same sample gain that the whole film did.
Their sum is checked against the 24-bit reference before they go to the editor.
"""
import argparse
import csv
import os
import tempfile
import subprocess as sp
import hashlib
import xml.etree.ElementTree as ET
import json
import shutil
from pathlib import Path
os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from shoot import CUTS,OUT,FPS,W,H,length,info
from acoustics import SR


GROUPS=[
    ('01-Air','风雨与环境',['weather','field']),
    ('02-Contact','脚步与受力',['contact','rustle']),
    ('03-Flight','鸟群与远号',['flock','signal']),
    ('04-Water','浪与水下',['water','under']),
    ('05-Pressure','低频与回声',['mass','reverb'])]
WORDS=['木板','孤树','透过柳叶','止步','天隙','脚印','越过沙脊','大漠上方','起飞','沙墙',
       '夺路','听见塔灯','失去地平线','窗熄灭','翻涌','击落','旧路','水线','归处']
PROFILE={'description':'天低处','width':str(W),'height':str(H),'progressive':'1','sample_aspect_num':'1',
         'sample_aspect_den':'1','display_aspect_num':'40','display_aspect_den':'17',
         'frame_rate_num':str(FPS),'frame_rate_den':'1','colorspace':'709'}
N=length*FPS

def prop(node,**kw):
    for k,val in kw.items():ET.SubElement(node,'property',name=k.replace('__',':')).text=str(val)
def timed(name,root,id,n):
    return ET.SubElement(root,name,{'id':id,'in':'0','out':str(n-1)})
def entry(root,name,i,n):
    return ET.SubElement(root,'entry',{'producer':name,'in':str(i),'out':str(i+n-1)})
def timecode(n):
    return f'{n//(3600*FPS):02d}:{n//(60*FPS)%60:02d}:{n//FPS%60:02d}:{n%FPS:02d}'

def timeline(folder,single=False,segments=None):
    title='天低处 · '+('母带' if single else '五轨音效')
    segments=segments or [(f'media/{tag}.mp4',sec*FPS,WORDS[i]) for i,(tag,_,_,sec,_) in enumerate(CUTS)]
    left=[('media/reference.flac','立体声母带')] if single else [('media/'+tag+'.flac',caption) for tag,caption,_ in GROUPS]
    nframes=sum(d for _,d,_ in segments)
    xml=ET.Element('mlt',{'LC_NUMERIC':'C','version':'7.30.0','producer':'main_bin','title':title})
    ET.SubElement(xml,'profile',PROFILE)
    def chain(name,src,caption,n,audio):
        e=timed('chain',xml,name,n)
        prop(e,length=n,eof='pause',resource=src,mlt_service='avformat',
             video_index=-1 if audio else 0,**{'audio_index':0 if audio else -1,'shotcut__caption':caption,'seekable':1})
        prop(e,**{'set.test_image' if audio else 'set.test_audio':1})
    for j,(src,caption) in enumerate(left):chain('aud'+str(j),src,caption,nframes,True)
    for i,(src,n,caption) in enumerate(segments):chain('vis'+str(i),src,caption,n,False)
    bin1=ET.SubElement(xml,'playlist',id='main_bin')
    prop(bin1,xml_retain=1)
    for i,(src,n,_) in enumerate(segments):entry(bin1,'vis'+str(i),0,n)
    for j in range(len(left)):entry(bin1,'aud'+str(j),0,nframes)
    black=timed('producer',xml,'black',nframes)
    prop(black,length=nframes,resource='0x000000ff',mlt_service='color',eof='pause',**{'set.test_audio':0})
    bg=ET.SubElement(xml,'playlist',id='background')
    entry(bg,'black',0,nframes)
    for j,(_,caption) in enumerate(left):
        pl=ET.SubElement(xml,'playlist',id='playlist'+str(j));prop(pl,shotcut__audio=1,shotcut__name=caption)
        entry(pl,'aud'+str(j),0,nframes)
    pl=ET.SubElement(xml,'playlist',id='picture')
    prop(pl,shotcut__video=1,shotcut__name='镜头')
    for i,(_,n,_) in enumerate(segments):entry(pl,'vis'+str(i),0,n)
    tractor=timed('tractor',xml,'tractor0',nframes)
    prop(tractor,shotcut=1,shotcut__projectAudioChannels=2,shotcut__projectFolder=0,title=title)
    ET.SubElement(tractor,'track',producer='background')
    for j in range(len(left)):ET.SubElement(tractor,'track',producer='playlist'+str(j),hide='video')
    ET.SubElement(tractor,'track',producer='picture',hide='audio')
    for j in range(len(left)):
        tr=timed('transition',tractor,'mix'+str(j),nframes)
        prop(tr,a_track=0,b_track=j+1,mlt_service='mix',always_active=1,start=1,sum=1,accepts_blanks=1)
    ET.indent(xml,space='  ')
    name='Reference.mlt' if single else 'Edit.mlt'
    ET.ElementTree(xml).write(folder/name,encoding='utf-8',xml_declaration=True)
    (folder/'profile').write_text(''.join(k+'='+str(v)+'\n' for k,v in PROFILE.items()))

def pcm(path):
    b=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),
                       '-vn','-f','f32le','-'])
    return np.frombuffer(b,'<f4').reshape((-1,2))
def flac(path,data):
    level=np.max(abs(data))
    if level>=1.:raise RuntimeError(('isolated stem clips',path,level))
    sp.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-',
            '-c:a','flac','-threads','1','-sample_fmt','s32','-compression_level','6',str(path)],
           input=data.astype('f').tobytes(),check=True)
def mix_stems(folder):
    # Derive the linked limiter gain from the reference mix, avoiding a second performance.
    ref=pcm(OUT/'mix.wav')
    tot=np.zeros_like(ref,dtype=np.float64)
    groups={}
    for tag,_,lst in GROUPS:
        groups[tag]=sum(pcm(OUT/'stems'/(key+'.wav')).astype('d') for key in lst)
        tot+=groups[tag]
    gain=np.sum(tot*ref,axis=1)/np.maximum(1e-12,np.sum(tot*tot,axis=1))
    gain=np.clip(gain,0,3.2)
    error=ref.copy().astype('d')
    for j,(tag,_,_) in enumerate(GROUPS):
        stem=groups[tag]*gain[:,None]
        # A transient can be larger on a soloed bus than in the stereo sum.
        # Keep the tiny excess on the residual return, never on a clipped file.
        stem=np.clip(stem,-.964,.964)
        if j==len(GROUPS)-1:stem=error
        dest=folder/(tag+'.flac')
        flac(dest,stem)
        decoded=pcm(dest)
        error-=decoded
        print('mix',tag,'peak',round(float(abs(decoded).max()),5),flush=True)
    flac(folder/'reference.flac',ref)
    err=float(np.max(np.abs(error)))
    assert err<3e-6 and np.array_equal(pcm(folder/'reference.flac'),ref)
    print('Sum minus master, absolute peak',err,flush=True)
    if (OUT/'effects.csv').exists():shutil.copy2(OUT/'effects.csv',folder.parent/'Effects.csv')
    (folder.parent/'audio-check.json').write_text(json.dumps({'max_abs_error':err,'sample_rate':SR,
                     'samples':len(ref),'tracks':len(GROUPS)},indent=2)+'\n')

def manifest(folder):
    entries=[]
    for file in sorted(folder.rglob('*')):
        if not file.is_file() or file.name=='checksums.sha256':continue
        with file.open('rb') as fp:h=hashlib.file_digest(fp,'sha256').hexdigest()
        entries.append(h+'  '+file.relative_to(folder).as_posix())
    (folder/'checksums.sha256').write_text('\n'.join(entries)+'\n')
def copy_media(src,dst):
    if dst.exists() and dst.samefile(src):return
    # A conform is atomic and may have replaced its file since the last edit.
    # Never write through an existing link to the previous encoded clip.
    with tempfile.TemporaryDirectory(dir=dst.parent) as safe:
        temp=Path(safe)/dst.name
        try:os.link(src,temp)
        except OSError:shutil.copy2(src,temp)
        temp.replace(dst)
def picture(session,print_dir):
    edl=['TITLE: HOLLOW WEATHER','FCM: NON-DROP FRAME','']
    with (session/'Cuts.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        cue=csv.writer(stream)
        cue.writerow(('EDL 序号','镜号','镜头','素材','起点','终点（不含）','帧数'))
        for i,(tag,_,_,sec,when) in enumerate(CUTS):
            movie=print_dir/(tag+'.view.mp4')
            expect=(W,H,'30/1',sec*FPS,'yuv420p')
            if info(movie)!=expect:raise ValueError(movie)
            src=tag+'.mp4'
            copy_media(movie,session/'media'/src)
            start=timecode(when*FPS);end=timecode((when+sec)*FPS)
            clip=timecode(sec*FPS)
            cue.writerow((i+1,f'{i:02d}',WORDS[i],src,start,end,sec*FPS))
            edl+=[f'{i+1:03d}  HW{i+1:02d}     V     C        00:00:00:00 {clip} {start} {end}',
                  f'* FROM CLIP NAME: {src}','']
    (session/'Picture.edl').write_text('\n'.join(edl))
    timeline(session);timeline(session,True)
    (session/'打开剪辑.txt').write_text("""天低处　Hollow Weather

请先完整解压这个文件夹，保持 media 与两个 mlt 文件的相对位置。

用 Shotcut 打开 Edit.mlt，可以在一条视频轨上重排 19 个独立片段，分别调整五条声音轨。Reference.mlt 使用同样的剪辑和一条经过限幅的无损立体声母带。修改前请另存工程，以便随时与原剪辑对照。

声音轨已经带有原混音的音量变化，播放时保持默认增益。想更细地调整颗粒、步态或风向，可在源码工程的 edit/mix.py 中修改，并重新执行 ./film audio 和 ./film edit。

Picture.edl 为 30 fps 非丢帧视频剪辑表。镜号与镜头手记、素材文件名一致，从 00 开始。EDL 序号从 001 开始。Cuts.csv 记录逐镜时间，Effects.csv 的时间单位是秒。所有媒体文件都由本片源码和声音材料生成，画面片段为成片同源的 H.264 视频流。
""")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audio-only',action='store_true')
    parser.add_argument('--picture-only',action='store_true')
    parser.add_argument('--session',type=Path,default=OUT/'Hollow-Weather-Edit')
    parser.add_argument('--print-dir',type=Path,default=OUT/'print')
    a=parser.parse_args()
    session=a.session
    (session/'media').mkdir(exist_ok=True,parents=True)
    if not a.picture_only:mix_stems(session/'media')
    if not a.audio_only:
        assert (session/'media'/'reference.flac').is_file()
        picture(session,a.print_dir)
        manifest(session)
    print(session)
if __name__=='__main__':main()
