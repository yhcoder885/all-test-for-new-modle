"""Place unmodified poses and source views in columns at one fixed scale.
The only registration parameters are the origin of each source drawing.
No local scaling, hair/face swaps or silhouette warps."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
base=Path(__file__).resolve().parents[1]
ref=Image.open(base/'refs/A.png').convert('RGB')
canvas=Image.new('RGB',(3*668,2*834+132),'#f6f5fa')
draw=ImageDraw.Draw(canvas)
try:
 font=ImageFont.truetype('DejaVuSans.ttf',19)
 title=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
 small=ImageFont.truetype('DejaVuSans.ttf',16)
except OSError:font=title=small=ImageFont.load_default()
for j,(name,origin,left,right) in enumerate([('front',295,0,626),('side',909,627,1163),('back',1453,1164,1774)]):
 x=668*j+6
 for y in (52,885):draw.rectangle([x,y,x+655,y+824],fill='white')
 crop=ref.crop((left,15,right,820))
 canvas.paste(crop,(x+328+left-origin,52))
 rendered=Image.open(base/'cache'/('chart-'+name+'.ppm')).resize((840,840),Image.Resampling.LANCZOS)
 canvas.paste(rendered.crop((92,8,748,833)),(x,885))
 draw.text((x+17,15),name.upper(),font=title,fill='#52426f')
 draw.text((x+420,15),'A    /    '+str(90*j)+' deg',font=font,fill='#78678d')
draw.text((24,1738),'01   ZipZipPipe   /   original reference                       02   Pearl   /   Blender mesh, frame 1',font=font,fill='#483d62')
draw.text((1682,1741),'CC BY-NC-SA 4.0',font=small,fill='#78678d')
canvas.save(base/'qa/compare.jpg',quality=95,subsampling=0)
canvas.thumbnail((1100,1200),Image.Resampling.LANCZOS)
canvas.save(base/'cache/aligned.jpg',quality=95)
