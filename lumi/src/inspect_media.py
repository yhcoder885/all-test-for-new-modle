"""Decode every output frame. Images are only laid out on review sheets.
For the locked-off take also track isolated luminance changes on the
left and right outer wing regions, away from the moving hand."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,numpy as np,subprocess,hashlib,math
root=Path(__file__).resolve().parents[1]
W=root/'cache';Q=root/'qa'
try:font=ImageFont.truetype('DejaVuSansMono.ttf',12)
except OSError:font=ImageFont.load_default()
def montage(rows,dest,num=6,n=180):
 count=math.ceil(len(rows)/num)
 canvas=Image.new('RGB',(num*n,count*(n+18)),'#efedf7')
 draw=ImageDraw.Draw(canvas)
 for i,(picture,title) in enumerate(rows):
  x=(i%num)*n;y=(i//num)*(n+18)
  canvas.paste(picture.resize((n-2,n-2),Image.Resampling.LANCZOS),(x+1,y+1))
  draw.text((x+8,y+n+1),title,fill='#443668',font=font)
 canvas.save(dest,quality=92,subsampling=0)
def audit(kind):
 result={'type':kind};checks=[];contact=[];positive=[];edges=[];wing_scores=[[],[]];groups=[];detail=[]
 if kind=='light':
  titles=json.loads((W/'angles.json').read_text())
  assert len(titles)==len(set(tuple(e) for e in titles))==288
  def frames():
   for i,(a,p) in enumerate(titles):
    with Image.open(W/'views'/('%03d.webp'%i)) as f:
     assert f.size==(742,742)
     yield f.convert('RGB'),'%05.1f / %+d'%(a,p)
  result['angles']=len(titles)
 else:
  fn=W/(kind+'.mp4')
  info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,pix_fmt,nb_frames,duration,avg_frame_rate','-of','json',str(fn)]))['streams'][0]
  result['stream']=info
  assert info['codec_name']=='h264' and info['avg_frame_rate']=='24/1' and info['pix_fmt']=='yuv420p'
  n=info['width'];assert info['height']==n
  assert int(info['nb_frames'])=={'motion':336,'orbit':432,'study':336}[kind]
  result['sha256']=hashlib.sha256(fn.read_bytes()).hexdigest()
  def frames():
   proc=subprocess.Popen(['ffmpeg','-loglevel','error','-threads','1','-filter_threads','1','-i',str(fn),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
   for i in range(int(info['nb_frames'])):
    b=proc.stdout.read(n*n*3)
    assert len(b)==n*n*3,(i,n)
    yield Image.frombytes('RGB',(n,n),b),'%03d / %05.2fs'%(i+1,i/24)
   assert not proc.stdout.read(1)
   assert proc.wait()==0
 for i,(f,title) in enumerate(frames()):
  if kind=='motion':
   # A large, unmotivated single-frame flash would make a connected patch
   # which differs from BOTH neighbors while they agree with each other.
   # Count candidates, including compression artifacts and moving ink.
   lum=np.asarray(f.convert('L'))
   areas=np.stack([lum[522:614,124:210],lum[522:614,750:836]]).astype(np.int16)
   checks.append(areas)
   if len(checks)>2:
    one,two,three=checks
    signal=(np.abs(two-one)>50)&(np.abs(two-three)>50)&(np.abs(three-one)<12)
    for k in (0,1):wing_scores[k].append(int(signal[k].sum()))
    checks.pop(0)
   if i+1 in (1,50,51,52,54,59,122,169,182,194,205,216,225,232,238,243,246,250,257,266,276,289,300,330):positive.append((f.copy(),title))
   if i+1 in (1,51,52,55,122,182,212,231,240,243,245,249,268,287,300,312):
    detail.append((f.crop((233,124,727,618)),title))
  if (kind=='orbit' and i%12==0) or (kind=='study' and i%10==0):positive.append((f.copy(),title))
  if kind=='light' or (kind=='orbit' and i%3==0) or (kind=='motion' and i%3==0):
   contact.append((f.resize((180,180),Image.Resampling.LANCZOS),title))
   if len(contact)==36:
    montage(contact,W/('%s-%02d.jpg'%(kind,len(groups))))
    groups.append(True);contact=[]
  sm=f.convert('L')
  rect=sm.point([255 if x<207 else 0 for x in range(256)]).getbbox()
  assert rect,(kind,i)
  x0,y0,x1,y1=rect
  border=min(x0,y0,f.width-x1,f.height-y1)
  edges.append(border)
  if i%96==0:print(kind,i,'edge',border,flush=True)
 if contact:montage(contact,W/('%s-%02d.jpg'%(kind,len(groups))))
 result['measured_frames']=len(edges);result['edge_luma_threshold']=207
 result['nearest_ink_to_border_px']=min(edges)
 result['nearest_frames_1_based']=[i+1 for i,e in enumerate(edges) if e==min(edges)][:18]
 if kind=='motion':
  result['wing_luma_screen']={'windows_xywh':[[124,522,86,92],[750,522,86,92]],'change_gt':50,'neighbors_diff_lt':12,'max_pixels':[max(row) for row in wing_scores],'max_frame':[row.index(max(row))+2 for row in wing_scores],'mean_pixels':[round(float(np.mean(row)),3) for row in wing_scores]}
  montage(positive,Q/'motion-review.jpg',6,244)
  montage(detail,Q/'expression-review.jpg',4,244)
 if kind in ('orbit','study'):montage(positive,Q/(kind+'-review.jpg'))
 if kind=='light':
  for i in range(8):
   assert (W/('light-%02d.jpg'%i)).is_file()
  result['recheck_views']=[titles.index(pair) for pair in [[277.5,2],[275,-20],[285,-53],[187.5,2]]]
 (Q/('media-'+kind+'.json')).write_text(json.dumps(result,indent=1))
 print(result,flush=True)
 if kind!='study':assert min(edges)>1
for k in sys.argv[1:]:audit(k)
