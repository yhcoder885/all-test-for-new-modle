"""Equal-height, ten-percent four-angle board derived from the orthographic frames."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path.cwd();D=P/'dress-renders';F=P/'inputs/02_turnaround_4view.jpg'
ref=Image.open(F).convert('RGB');names=['front','angle','side','back'];nums=[Image.open(D/f'{x}.png').convert('RGBA') for x in names]
outputs=P/'release/previews/v5_gateB/wip';outputs.mkdir(parents=True,exist_ok=True)
h0=[];h1=[]
for im in nums:
 q=np.flatnonzero(np.sum(np.array(im)[:,:,3]>88,axis=1)>=3);h0.append(int(q[0]));h1.append(int(q[-1]))
y0=min(h0);y1=max(h1)
W,H=336,632;top,bot=23,607
color='#eeebf2'
def f(n):return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',n,index=2)
def pose(im,y0,y1,x):
 k=(y1-y0)/(bot-top)
 return im.transform((W,H),Image.Transform.AFFINE,(k,0,x-k*W/2,0,k,y0-k*top),Image.Resampling.BICUBIC,fillcolor=color)
def ruled(im):
 im=im.convert('RGBA');ov=Image.new('RGBA',im.size,(0,0,0,0));t=ImageDraw.Draw(ov)
 for i in range(11):
  y=round(top+i*(bot-top)/10);t.line((0,y,W,y),fill=(167,58,75,150) if i in (0,10) else (64,88,141,82),width=1)
  if i in (0,5,10):t.text((4,y-16),str(100-i*10)+'%',font=f(12),fill=(103,60,91,228))
 return Image.alpha_composite(im,ov).convert('RGB')
G=14;CW=4*W+5*G
o=Image.new('RGB',(CW,2*H+210),'#17202d');d=ImageDraw.Draw(o)
samples=json.load(open('step2a-measurements.json'))
d.text((G,9),'星野铃 V5 · 制服四视同高检查',font=f(35),fill='#f0ecf7')
d.text((G,60),f"上：原画四视　下：真实模型　肩区外沿实测 {samples['shoulder_max_m']*1000:.1f} mm · 白领到下巴 {samples['collar_gap_m']*1000:.1f} mm",font=f(20),fill='#c0cae0')
labels=['正面','斜侧 3/4','侧面 90°','背面']
for i in range(4):
 x=G+i*(W+G)
 d.text((x+2,94),labels[i],font=f(19),fill='#e7deef')
 o.paste(ruled(pose(ref.crop((i*ref.width//4,0,(i+1)*ref.width//4,ref.height)),30,746,ref.width/8)),(x,123))
 a=Image.new('RGBA',nums[i].size,color);a.alpha_composite(nums[i])
 o.paste(ruled(pose(a.convert('RGB'),y0,y1,nums[i].width/2)),(x,H+153))
o.save(outputs/'01-v5-body-4view-grid.png',optimize=True)
print('body original anchors 30 746; model alpha anchors',y0,y1,samples)
