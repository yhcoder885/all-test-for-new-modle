"""Investigate single-frame artifacts separately from sweeping silhouettes.
All five displayed frames per wing have the same color transform and enlargement."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,subprocess
from scipy.ndimage import maximum_filter,minimum_filter,label
root=Path(__file__).resolve().parents[1]
Q=root/'qa';file=root/'cache/motion.mp4'
m=json.loads((Q/'media-motion.json').read_text())['wing_luma_screen']
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-i',str(file),'-vf','crop=780:220:90:410','-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
try:font=ImageFont.truetype('DejaVuSansMono.ttf',15)
except OSError:font=ImageFont.load_default()
sheet=Image.new('RGB',(5*266,2*282),'#f2eff8')
drawer=ImageDraw.Draw(sheet)
ring=[]
maxima=[(0,0,0),(0,0,0)];centers=m['max_frame']
sums=[[],[]]
for i in range(1,337):
 raw=proc.stdout.read(780*220*3)
 assert len(raw)==780*220*3
 f=Image.frombytes('RGB',(780,220),raw)
 lum=np.asarray(f.convert('L'),np.int16)
 ch=[]
 for k,(x,y,w,h) in enumerate(m['windows_xywh']):
  x-=90;y-=410
  if abs(i-centers[k])<=2:
   cx=(2+i-centers[k])*266;cy=k*282
   stamp=f.crop((x-24,y-27,x+106,y+103)).resize((260,260),Image.Resampling.NEAREST)
   sheet.paste(stamp,(cx+3,cy+1));drawer.text((cx+6,cy+261),'%s   %03d'%('RL'[k],i),font=font,fill='#4a3965')
  ch.append(lum[y-4:y+h+4,x-4:x+w+4])
 one=np.stack(ch)
 ring.append((one,minimum_filter(one,(1,9,9)),maximum_filter(one,(1,9,9))))
 if len(ring)==3:
  (p,pl,ph),(a,al,ah),(n,nl,nh)=ring
  candidate=(abs(a-p)>50)&(abs(a-n)>50)&(abs(p-n)<12)
  outside=(a<np.minimum(pl,nl)-35)|(a>np.maximum(ph,nh)+35)
  for k in (0,1):
   mask=(candidate&outside)[k,4:-4,4:-4]
   sums[k].append(int(mask.sum()))
   cc,l=label(mask,structure=np.ones((3,3)))
   size=int(np.bincount(cc.ravel())[1:].max()) if l else 0
   maxima[k]=max(maxima[k],(size,int(mask.sum()),i-1))
  ring.pop(0)
assert proc.wait()==0
sheet.save(Q/'wing-review.png')
out={'focus_frames':centers,'windows_xywh':m['windows_xywh'],'neighbor_radius_px':4,'threshold_outside_neighbor_luma_range':35,'largest_8_connected_px':[t[0] for t in maxima],'max_pixels':[max(row) for row in sums],'total_interior_frames':334,'frames_with_candidate':[sum(1 for x in row if x) for row in sums]}
print(out)
(Q/'wing-review.json').write_text(json.dumps(out,indent=1))
