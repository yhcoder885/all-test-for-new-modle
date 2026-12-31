"""Render the independent 16:9 theatrical cover from the storm set.
Requires Pillow, Noto Serif CJK SC, and Noto Serif Display.
"""
from pathlib import Path
import os, sys, subprocess as sp
from PIL import Image, ImageDraw, ImageFont, ImageCms
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'edit'))
from shoot import ROOT, OUT
folder=OUT/'book'
folder.mkdir(exist_ok=True,parents=True)
w,h=2560,1440
t=142
def plate(reuse=False):
    env=dict(os.environ,OMP_WAIT_POLICY='PASSIVE',OMP_NUM_THREADS=os.getenv('FILM_THREADS','2'))
    raw=folder/'front.rgb48'
    if not(reuse and raw.is_file() and raw.stat().st_size==w*h*6):
        rgb=sp.check_output([str(ROOT/'build/fen'),'3',str(t),str(t+1),str(w),str(h),'30','2'],env=env)
        assert len(rgb)==w*h*3
        response=sp.check_output([str(ROOT/'build/print'),str(w),str(h),'3','30',str(t)],input=rgb,env=env)
        assert len(response)==w*h*6
        raw.write_bytes(response)
    return Image.frombytes('RGB',(w,h),raw.read_bytes(),'raw','RGB;16L')

def typeset(s,x,y,scale,space,cn=True,fill='#ecebe4'):
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc' if cn else
                         '/usr/share/fonts/truetype/noto/NotoSerifDisplay-Regular.ttf',
                         size=scale,index=2 if cn else 0)
    width=sum(f.getlength(c) for c in s)+space*(len(s)-1)
    left=x-width*.5
    for c in s:
        draw.text((round(left),y),c,font=f,anchor='ls',fill=fill)
        left+=f.getlength(c)+space

def srgb():return ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
if __name__=='__main__':
    img=plate('--reuse' in sys.argv)
    draw=ImageDraw.Draw(img)
    typeset('天低处',550,548,198,54)
    typeset('HOLLOW  WEATHER',550,654,39,15,False,'#dbd5c7')
    img.save(OUT/'Hollow-Weather-Cover.jpg',quality=98,subsampling=0,optimize=True,icc_profile=srgb())
    print(OUT/'Hollow-Weather-Cover.jpg')
