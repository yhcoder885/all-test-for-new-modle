"""Lay out the existing optical renders. Never resize either 512px V7 macro."""
from pathlib import Path
import argparse
from hashlib import sha256
from PIL import Image,ImageDraw,ImageFont

BG='#eeeaf3';PAPER='#f9f7fb';CARD='#f6f3f9';INK='#251e39';SUB='#625774';ACCENT='#6d4c88';LINE='#dcd1e7';BLUE='#815f91'
FONTS=Path('/usr/share/fonts/opentype/noto')
_FONT_CACHE={}
def font(size,strong=False):
    k=size,strong
    if k not in _FONT_CACHE:
        src=FONTS/f'NotoSansCJK-{"Bold" if strong else "Regular"}.ttc'
        if not src.exists():raise SystemExit('Install Noto CJK (e.g. fonts-noto-cjk) for these boards.')
        _FONT_CACHE[k]=ImageFont.truetype(str(src),size,index=2)
    return _FONT_CACHE[k]
def put(im,xy,label,size=20,c=INK,strong=False):
    ImageDraw.Draw(im).text(xy,label,font=font(size,strong),fill=c,anchor='lt')
def load(root,k):
    return Image.open(root/(k+'.png')).convert('RGBA')
def paste(im,overlay,xy):
    im.paste(overlay,xy,overlay.getchannel('A')if overlay.mode=='RGBA' else None)
def resize(im,size):
    return im.resize(size,Image.Resampling.LANCZOS)
def contain(im,w,h):
    c=im.copy();c.thumbnail((w,h),Image.Resampling.LANCZOS)
    return c
def clip_resize(im,box,w,h):
    src=im.crop(box);s=max(w/src.width,h/src.height);src=resize(src,(round(src.width*s),round(src.height*s)))
    x=(src.width-w)//2;y=(src.height-h)//2
    return src.crop((x,y,x+w,y+h))
def stick(im,card,bounds):
    x,y,w,h=bounds
    pane=Image.new('RGB',(w,h),PAPER)
    c=ImageDraw.Draw(pane)
    c.rectangle((0,0,w-1,h-1),outline=LINE)
    w0,h0=card.size
    xp=(w-w0)//2;yp=(h-h0)//2
    paste(pane,card,(xp,yp));im.paste(pane,(x,y))

def header(im,n,title,note):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((36,24,278,55),radius=13,fill='#ded2eb')
    put(im,(51,30),n,16,ACCENT,True)
    put(im,(39,66),title,34,INK,True)
    put(im,(41,115),note,17,SUB)

def head_reference(ref):
    # Canonical front crop from the signed 03 reference; observed crown
    # (excluding ahoge) y=71 and chin y=368. No horizontal/vertical stretch.
    source=ref.crop((0,0,510,469))
    ratio=250/(368-71)
    resized=resize(source,(round(source.width*ratio),round(source.height*ratio)))
    pane=Image.new('RGB',(420,450),'white')
    pane.paste(resized,(210-round(227*ratio),95-round(71*ratio)))
    return pane
def marker_grid(img,x,y,w,h,skip_first=20):
    # Numeric witness is additive: raw images remain untouched.
    overlay=Image.new('RGBA',(w,h));d=ImageDraw.Draw(overlay)
    for i in range(0,h,25):
        d.line((0,i,w,i),fill=(100,61,125,74 if i%50 else 105),width=1)
        if i%50==0:d.text((7,i+1),str(i),fill=(104,72,126,209),font=font(13))
    for i in range(skip_first,w,25):d.line((i,0,i,h),fill=(93,61,126,53 if i%50 else 85))
    for i in (95,345):
        if i<h:d.line((0,i,w,i),fill=(134,63,115,170),width=1)
    paste(img,overlay,(x,y))

def whole(ref,base,candidate,out):
    fig=[head_reference(ref),load(base,'neutral_face'),load(candidate,'natural_face'),
         resize(load(candidate,'natural_half'),(339,450)),resize(load(candidate,'natural_full'),(312,450))]
    labels=[('原画正面','03 概念图 · 冠顶不计呆毛'),
       ('Gate 2 原生少女脸','锁定真实正镜 · 原生中性'),('V7 新正面','同镜同冠颏高度 · 自然微笑'),
       ('V7 自然半身','真实半身正镜 · 同一姿势'),('V7 全身站姿','真实全身正镜 · 同一姿势')]
    x=36;y=163;h=450;g=18
    W=x*2+sum(i.width for i in fig)+g*4;H=727
    im=Image.new('RGB',(W,H),BG)
    header(im,'SUZU / V7 GATE 1','先看整体｜星野铃脸与正常视距',
       '三张近景以冠顶至颏 250 px 对齐；半身与全身保留各自真实距离。原画不镜像。')
    rect=[]
    for im2,(name,sub) in zip(fig,labels):
        rect.append((x,y,im2.width,h))
        stick(im,im2,rect[-1]);put(im,(x+12,y+h+15),name,21,INK,True);put(im,(x+12,y+h+48),sub,16,SUB)
        x+=im2.width+g
    im.save(out/'whole_face_and_body_audit.png',compress_level=7)
    grid=im.copy()
    for i,r in enumerate(rect):
        marker_grid(grid,*r)
    put(grid,(41,688),'25 px 网格｜近景第 95 / 345 行对应冠顶 / 颏点；其余两格仅作比例参考。',16,ACCENT,True)
    grid.save(out/'whole_face_and_body_audit_grid.png',compress_level=7)

def eye_and_expression(ref,r,output):
    top_y=157;sz=512;margin=32;gutter=18;mw=margin*2+4*sz+3*gutter
    im=Image.new('RGB',(mw,1520),BG)
    header(im,'SUZU / V7 GATE 1','同侧真微距｜五组联动表情',
       '原画屏幕右的独眼为角色解剖左（内眦在左）；左侧主对照不翻像。另一眼单列。V7 单眼每幅由 Blender 独立 512 px 实渲。')
    conceptual_left=clip_resize(ref,(989,477,1206,748),512,512)
    # Secondary eye on 03 front corresponds to anatomical right / screen left.
    conceptual_right=clip_resize(ref,(125,205,221,305),512,512)
    imgs=[conceptual_left,load(r,'eye_anatomical_L'),conceptual_right,load(r,'eye_anatomical_R')]
    for i,xx in enumerate([('原画独眼：画面右','角色解剖左 / 主对照 01'),('V7 原生 512：画面右','角色解剖左 / 主对照 02'),
                          ('原画正面局部：画面左','角色解剖右 / 辅助正面裁切'),('V7 原生 512：画面左','角色解剖右 / 辅助真实镜头')]):
        x=margin+i*(sz+gutter)
        if i in (1,3):assert imgs[i].size==(512,512)
        stick(im,imgs[i],(x,top_y,sz,sz));put(im,(x+6,top_y+sz+13),xx[0],21,INK,True)
        put(im,(x+7,top_y+sz+44),xx[1],16,SUB)
    put(im,(40,765),'五组表情｜自然、元气、治愈、惊讶、俏皮与完整闭合',28,INK,True)
    expr=['natural','open','healing','surprise','wink','closed']
    name=[('01 自然微笑','原画正面'),('02 元气张口笑','原画左下 · 笑眼联动'),('03 治愈眯眼笑','原画中下 · 暖弧'),('04 可爱惊讶','原画右下 · 小圆嘴'),('05a 俏皮 Wink','角色解剖左闭 / 右开'),('05b 双眼闭合','没有单独原画表情板')]
    refbox=[(97,145,368,416),(20,475,315,747),(359,474,639,746),(685,476,958,749),None,None]
    pwidth=340;x0=(mw-(pwidth*6+12*5))//2
    render_y=821
    for j,(key,(tag,desc),bbox) in enumerate(zip(expr,name,refbox)):
        x=x0+j*(pwidth+12)
        # Real normal-distance face optics; only scale uniformly as a board tile.
        ic=resize(load(r,key+'_face'),(320,343))
        stick(im,ic,(x,render_y,pwidth,350))
        put(im,(x+8,render_y+363),tag,21,INK,True);put(im,(x+9,render_y+394),desc,16,SUB)
        yy=render_y+430
        if bbox:
            small=contain(ref.crop(bbox),253,236);stick(im,small,(x,yy,pwidth,231))
            put(im,(x+10,yy+6),'03 · 原画参考',14,ACCENT,True)
        else:
            src=load(r,'wink_macro_L' if key=='wink' else 'closed_macro_L')
            icrop=src.crop((167,178,363,342))
            sm=contain(icrop,227,222)
            stick(im,sm,(x,yy,pwidth,231))
            put(im,(x+10,yy+6),'V7 · 闭合核验局部',14,ACCENT,True)
    im.save(output/'same_side_eye_and_5expr.png',compress_level=7)
def main():
    a=argparse.ArgumentParser()
    a.add_argument('--reference',type=Path,required=True)
    a.add_argument('--baseline',type=Path,required=True)
    a.add_argument('--candidate',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True)
    q=a.parse_args();q.out.mkdir(parents=True,exist_ok=True)
    if sha256(q.reference.read_bytes()).hexdigest()!="83741e8541695d4684872d1d087f208f32f0f547099f1c113490b92090a2cb49":
        raise ValueError("Use the signed Round 29 concept sheet, no crops or flipped inputs.")
    ref=Image.open(q.reference).convert('RGB')
    if ref.size!=(1376,768):raise ValueError('Needs unmodified 03 concept sheet')
    whole(ref,q.baseline,q.candidate,q.out)
    eye_and_expression(ref,q.candidate,q.out)

if __name__=='__main__':main()
