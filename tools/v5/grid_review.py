"""Same displayed crown-to-chin scale, with explicit 25px grid and matched anchors."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
S=Path.cwd();R=S/'renders';O=S/'release/previews/v5_gateA/wip';O.mkdir(parents=True,exist_ok=True)
ref=Image.open(S/'inputs/03_face_expressions_props.jpg').convert('RGB').crop((0,0,518,454))
# Landmarks on the unscaled canonical reference RGB image, excluding the ahoge.
r_crown,r_chin,r_center=71.0,368.0,229.0
# For the rendered orthographic camera, camera center at world Z 1.465. Blender
#'s larger output axis is vertical, so scale is 760 / 0.490 pixels per metre.
landmark=json.load(open(S/'v5-landmarks.json'));v_crown=landmark['crown_raw'];v_chin=landmark['chin_raw']
W,H=360,450;top,bottom=95,345
palette='#eeeaf2'
def photo(name):
 p=Image.open(R/f'{name}.png').convert('RGBA');x=Image.new('RGBA',p.size,palette);x.alpha_composite(p);return x.convert('RGB')
def norm(im,upper,lower,x):
 s=(lower-upper)/(bottom-top)
 return im.transform((W,H),Image.Transform.AFFINE,(s,0,x-s*(W/2),0,s,upper-s*top),Image.Resampling.BICUBIC,fillcolor=palette)
def grid(im):
 im=im.convert('RGBA');q=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(q)
 for a in range(0,W,25):d.line((a,0,a,H), fill=(82,109,153,77))
 for a in range(0,H,25):d.line((0,a,W,a), fill=(82,109,153,77))
 for a,l in [(top,'发顶 95 px'),(bottom,'下巴 345 px')]:
  d.line((0,a,W,a),fill=(178,65,81,200),width=2)
  d.rounded_rectangle((3,a+3,98,a+22),radius=3,fill=(249,222,225,235))
  d.text((7,a+3),l,font=font(13),fill=(125,26,46,255))
 return Image.alpha_composite(im,q).convert('RGB')
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(s):return ImageFont.truetype(fp,s,index=2)
model=norm(photo('front'),v_crown,v_chin,320);original=norm(ref,r_crown,r_chin,r_center)
top_tiles=[('原画正面',grid(original)),('模型正面',grid(model)),('50% 叠图',grid(Image.blend(original,model,.5)))]
top_tiles += [(label,norm(photo(n),v_crown,v_chin,320)) for n,label in [('angle','斜侧 3/4'),('side','侧面 90°'),('back','正背面')]]
gap=12;CW=W*6+gap*7;y=95
can=Image.new('RGB',(CW,1013),'#181f2c');d=ImageDraw.Draw(can)
d.text((gap,12),'星野铃 V5 · Step 1 发型与原生表情',font=font(39),fill='#efeaf5')
d.text((gap,62),'原画与正面使用同一显示头高 250 px；红线标记发顶与下巴，蓝线为 25 px 网格。',font=font(20),fill='#bdc8db')
for i,(label,im) in enumerate(top_tiles):
 x=gap+i*(W+gap);can.paste(im,(x,y));d.text((x+4,y+H+4),label,font=font(21),fill='#e2def1')
for i,label in enumerate(('自然微笑','元气张口笑','治愈眯眼笑','可爱惊讶')):
 p=photo('expr-'+str(i));p.thumbnail((350,378),Image.Resampling.LANCZOS);x=(CW-(350*4+gap*3))//2+i*(350+gap)
 can.paste(p,(x+(350-p.width)//2,590));d.text((x+12,974),label,font=font(21),fill='#e2def1')
can.save(O/'01-v5-face-hair-grid.png',optimize=True)
json.dump({'ref_y':[r_crown,r_chin],'raw_render_y':[v_crown,v_chin],'display_y_px':[top,bottom],'separation_px':250,'grid_step_px':25},open(S/'grid-proof.json','w'),indent=2)
