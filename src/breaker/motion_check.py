"""Review an actual encoded preview at native timing and export unlabelled strips."""
from pathlib import Path
from subprocess import Popen,check_output,PIPE
from argparse import ArgumentParser
from fractions import Fraction
from PIL import Image
import json
import numpy as np

parser=ArgumentParser()
parser.add_argument('movie',type=Path)
parser.add_argument('folder',type=Path)
parser.add_argument('--cuts',nargs='+',type=float,default=[0,2,7,12,15,17])
args=parser.parse_args()
args.folder.mkdir(parents=True,exist_ok=True)
probe=json.loads(check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,avg_frame_rate,nb_frames','-of','json',str(args.movie)]))
stream=next(s for s in probe['streams'] if s['codec_type']=='video')
rate=Fraction(stream['avg_frame_rate'])
W=330
H=round(W*stream['height']/stream['width'])
cmd=['ffmpeg','-v','error','-threads','1','-i',str(args.movie),'-an','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-']
frames=check_output(cmd)
images=np.frombuffer(frames,np.uint8).reshape(-1,H,W,3)
assert len(images)==int(stream['nb_frames'])
lum=np.dot(images,[.24,.69,.07]).astype(np.float32)
for i,(a,b) in enumerate(zip(args.cuts[:-1],args.cuts[1:])):
 start=max(0,round(rate*a)); stop=min(len(images),round(rate*b))
 if stop-start<2: continue
 delta=np.abs(np.diff(lum[start:stop],axis=0))
 rms=np.sqrt((delta*delta).mean(axis=(1,2)))
 pals=np.linspace(start,stop-1,12).round().astype(int)
 canvas=Image.new('RGB',(W*3+4,H*4+6))
 for k,j in enumerate(pals):
  canvas.paste(Image.fromarray(images[j]),((W+2)*(k%3),(H+2)*(k//3)))
 canvas.save(args.folder/f'strip{i}.jpg',quality=92)
 peak=np.argmax(rms)
 print(f'{i}  frame count {stop-start}  mean={lum[start:stop].mean():.1f}   cut excluded max RMS={max(rms):.2f} @ frame {start+peak+1}   median={np.median(rms):.2f}   stills={np.sum(rms<.2)}')
 if max(rms)>np.median(rms)*2.2:
  peak=max(start,min(stop-6,start+peak-2))
  canvas=Image.new('RGB',(W*3+4,H*2+2))
  for k in range(6):
   canvas.paste(Image.fromarray(images[peak+k]),((W+2)*(k%3),(H+2)*(k//3)))
  canvas.save(args.folder/f'peak{i}.jpg',quality=94)
