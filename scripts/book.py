"""Print the film notebook as a PDF from actual graded frames and pre-cut audio.
Optional dependencies beyond the main film are PyMuPDF, fontTools, Pillow, Noto.
"""
from pathlib import Path
import sys, subprocess as sp, os, json, hashlib
from io import BytesIO

os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import fitz
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.fontBuilder import FontBuilder
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from shoot import OUT, CUTS, FPS, W, H, length, ROOT, sha
from session import WORDS, GROUPS
from functools import lru_cache

# A single selected 0-based frame from each negative, used in the register as well.
STILLS=[48,72,46,142,70,42,112,124,77,35,45,92,80,45,24,43,114,85,169]
assert len(STILLS)==len(CUTS)==19
WORK=OUT/'book'
WORK.mkdir(parents=True,exist_ok=True)
MEDIA=OUT/'Hollow-Weather-Edit'/'media'
DRAFT='--layout' in sys.argv
ONLY='--one' in sys.argv
TYPE=Path('/usr/share/fonts')
DOC=fitz.open()
WHITE='eeeae1'; INK='172424'; PAPER='f3efe6'; DEEP='122224'
SAGE='bacac1'; DIM='596765'; OCHRE='ceaa77'; SOIL='85542e'
FONTS={'song':('opentype/noto/NotoSerifCJK-Regular.ttc',2),
       'hei':('opentype/noto/NotoSansCJK-Regular.ttc',2),
       'mono':('truetype/noto/NotoSansMono-Regular.ttf',None),
       'latin':('truetype/noto/NotoSerifDisplay-Regular.ttf',None)}

def col(c):
    return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def time_at(i):
    f=CUTS[i][4]*FPS+STILLS[i]
    return f'{f//(FPS*60):02d}:{(f//FPS)%60:02d}:{f%FPS:02d}'
@lru_cache(None)
def face(id):
    path,index=FONTS[id]
    chars=''.join(sorted(set(Path(__file__).read_text()+''.join(WORDS)+''.join(t[1] for t in GROUPS))))
    opts=subset.Options()
    opts.layout_features=[]
    opts.hinting=False
    opts.drop_tables+=['BASE','GDEF','GPOS','GSUB','vhea','vmtx','VORG']
    sub=subset.Subsetter(options=opts)
    sub.populate(text=chars)
    cache=WORK/(id+'-quad-'+hashlib.sha256(chars.encode()).hexdigest()[:16]+'.otf')
    if cache.is_file():return cache.read_bytes()
    with TTFont(TYPE/path,fontNumber=index if index is not None else -1,lazy=True) as font:
        sub.subset(font)
        data=BytesIO()
        if 'CFF ' in font:
            # Remap subset CIDs to compact TrueType glyphs for PDF readers that
            # disagree on CFF subfonts selected out of a Pan-CJK collection.
            fb=FontBuilder(font['head'].unitsPerEm,isTTF=True)
            gs=font.getGlyphSet()
            fb.setupGlyphOrder(font.getGlyphOrder())
            fb.setupCharacterMap(font.getBestCmap())
            glyphs={}
            for glyph in font.getGlyphOrder():
                pen=TTGlyphPen(None)
                gs[glyph].draw(Cu2QuPen(pen,max_err=.65,reverse_direction=True))
                glyphs[glyph]=pen.glyph()
            fb.setupGlyf(glyphs)
            fb.setupHorizontalMetrics(font['hmtx'].metrics)
            asc,desc=font['hhea'].ascent,font['hhea'].descent
            fb.setupHorizontalHeader(ascent=asc,descent=desc)
            name='Weather '+id
            fb.setupNameTable({'familyName':name,'styleName':'Regular',
                'uniqueFontIdentifier':name,'fullName':name,'psName':name.replace(' ',''),
                'copyright':font['name'].getDebugName(0) or 'The Noto Project Authors',
                'licenseDescription':'SIL Open Font License, Version 1.1',
                'licenseInfoURL':'https://openfontlicense.org/'})
            fb.setupOS2(sTypoAscender=asc,sTypoDescender=desc,usWinAscent=asc,usWinDescent=-desc)
            fb.setupPost()
            fb.save(data)
        else:font.save(data)
        cache.write_bytes(data.getvalue())
        return data.getvalue()
@lru_cache(None)
def metric(id):
    return fitz.Font(fontbuffer=face(id))
def new(bg):
    page=DOC.new_page(width=960,height=720)
    page.draw_rect(page.rect,color=None,fill=col(bg))
    return page
def write(p,x,y,s,size,fill=INK,key='hei',track=0,align='left',limit=None):
    f=metric(key)
    if any(not f.has_glyph(ord(c)) for c in s):
        raise ValueError((key,s,[c for c in s if not f.has_glyph(ord(c))]))
    p.insert_font(fontname=key,fontbuffer=face(key))
    width=f.text_length(s,fontsize=size)+track*(len(s)-1)
    if align=='right': x-=width
    if align=='mid': x-=width*.5
    assert x>=0 and x+width<961 and (limit is None or x+width<limit),(s,x,width,limit)
    for token in s if track else [s]:
        p.insert_text((x,y),token,fontname=key,fontsize=size,color=col(fill))
        x+=f.text_length(token,fontsize=size)+track
def code(p,x,y,s,fill=DIM,size=11,align='left'):
    write(p,x,y,s,size,fill,'mono',align=align)
def rule(p,x,y,to,c,w=.55):
    p.draw_line((x,y),(to,y),width=w,color=col(c))
def page_no(p,i,dark=False):
    line='465454' if dark else 'b5bbb1'
    c=SAGE if dark else DIM
    rule(p,40,665,920,line)
    write(p,40,692,'天低处',11,c,'song',2)
    write(p,105,692,'HOLLOW WEATHER',10,c,'latin',2)
    code(p,920,692,f'{i:02d}    /    07',c,11,'right')

@lru_cache(None)
def frame(i,big):
    key=CUTS[i][0]
    inp=OUT/'print'/(key+'.archive.mp4')
    if DRAFT and not inp.exists():
        return None
    meta=json.loads((OUT/'print'/(key+'.json')).read_text())
    assert inp.stat().st_size==meta['sizes']['archive'] and STILLS[i]<meta['spec']['take']['spec']['frames']
    if not DRAFT:
        assert meta['spec']['print_sha']==sha(ROOT/'build/print')
        assert meta['spec']['take']['spec']['size']==[W,H]
    stamp=hashlib.sha256(str(meta['spec']).encode()).hexdigest()[:12]
    cache=WORK/f'{key}-{STILLS[i]}-{stamp}-{"full" if big else "sm"}.jpg'
    if not cache.exists():
        assert 0<=STILLS[i]<CUTS[i][3]*FPS
        cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','1','-filter_threads','1',
             '-ss',f'{STILLS[i]/FPS-.0005:.6f}','-i',str(inp),
             '-frames:v','1','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
        data=sp.check_output(cmd)
        assert len(data)==W*H*3
        im=Image.frombytes('RGB',(W,H),data)
        sizes=[(True,im),(False,im.resize((640,272),Image.Resampling.LANCZOS))]
        for q,img in sizes:
            dest=WORK/f'{key}-{STILLS[i]}-{stamp}-{"full" if q else "sm"}.jpg'
            img.save(dest,subsampling=0,quality=96 if q else 91)
    return cache
def picture(p,i,x,y,width):
    pth=frame(i,width>480)
    area=fitz.Rect(x,y,x+width,y+width*H/W)
    if pth is None:
        p.draw_rect(area,color=None,fill=col('384643'))
        code(p,x+width/2,(area.y0+area.y1)*.5,f'{i:02d}',WHITE,12,'mid')
    else:p.insert_image(area,filename=str(pth))
def front():
    p=new(DEEP)
    write(p,40,47,'镜头手记',14,WHITE,'song',4)
    code(p,920,47,'19 SHOTS    /    30 FPS    /    01:18',SAGE,12,'right')
    picture(p,1,0,78,960)
    write(p,41,588,'天低处',63,WHITE,'song',12)
    write(p,45,634,'HOLLOW WEATHER',17,SAGE,'latin',5)
    write(p,520,559,'第一次听见木头响，脚还踩在上面。',18,WHITE,'song')
    write(p,520,599,'再认出这条路，它已沉到水底。',18,WHITE,'song')
    rule(p,40,665,920,'465454')
    code(p,40,692,'FRAME    '+time_at(1),SAGE)
    code(p,920,692,'01    /    07',SAGE,11,'right')
chapters=[
 ('雨谷','FEN','00:00','00:21',3,0,'先低头走路',
  ['木道太窄，右脚落偏一点就会踩进水里。','视线顺着弯道找到灯，脚步才慢下来。',
   '这时再往上看，头顶能漏进雨的地方只剩一道缝。'],
  '近处的水面同时接住了草影和雨点。'),
 ('穹顶','HOLLOW','00:21','00:42',7,8,'沙子往哪儿去',
  ['脚印的边沿正在往下塌。顺着坡爬上去，','一直到看见光柱的顶端，才发现沙漠有屋顶。',
   '第一声鸦鸣从远处传来，过了一会儿，翅膀才擦过耳边。'],
  '鸦群掠过光束，翅尖靠得很近。'),
 ('海阶','BREAKER','00:42','00:59',12,13,'地平线在靠近',
  ['先让眼睛认准一盏灯。铁栏杆在手边，塔还很远。','塔后的暗线越升越高，白沫沿着暗线往下掉。',
   '灯扫过来时，浪里短暂地有了颜色。'],
  '浪花到达塔窗，近处还有一层水。'),
 ('水面','DEEP','00:59','01:18',18,16,'同一扇窗',
  ['沉下去后，先能分清上下的是几串气泡。','水下有断掉的旧木道，有一根还牵在柱上的线。',
   '等水从眼前流干，沿着线，又看见了那扇窗。'],
  '水下的木头还在响。')]
def plate(i):
    title,section,start,end,main,second,heading,lines,caption=chapters[i]
    dark=i in [1,3]
    bg,c,sub,hot=(DEEP,WHITE,SAGE,OCHRE) if dark else (PAPER,INK,DIM,SOIL)
    p=new(bg)
    picture(p,main,0,0,960)
    write(p,41,450,title,17,hot,'song',3)
    code(p,106,449,f'{section}    /    {start} - {end}',sub,11)
    code(p,920,449,'FRAME    '+time_at(main),sub,11,'right')
    write(p,40,510,heading,32,c,'song',1.6)
    for j,line in enumerate(lines):
        write(p,40,556+j*30,line,16,c,'hei',limit=604)
    picture(p,second,628,475,292)
    code(p,628,619,time_at(second),hot,10)
    write(p,628,640,caption,12,sub,'hei',limit=922)
    page_no(p,i+2,dark)

def register():
    p=new(PAPER)
    write(p,40,59,'剪口',28,INK,'song',4)
    code(p,920,56,'FRAME REGISTER    /    00:00:00  -  01:17:29',DIM,11,'right')
    for i,shot in enumerate(CUTS):
        x=40+178*(i%5)
        y=90+135*(i//5)
        picture(p,i,x,y,168)
        code(p,x,y+91,f'{i:02d}',SOIL,11)
        write(p,x+24,y+91,WORDS[i],13,INK)
        code(p,x+168,y+91,f'{shot[3]}s',DIM,10,'right')
        code(p,x,y+111,time_at(i),DIM,10)
    write(p,752,560,'画面下方为镜号和镜长。',12,DIM)
    write(p,752,585,'时间码标记所选帧的位置。',12,DIM)
    write(p,752,610,'分、秒、帧从零开始计数。',12,DIM)
    page_no(p,6)
def waveform(name):
    inp=MEDIA/(name+'.flac')
    cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(inp),
         '-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-']
    x=np.frombuffer(sp.check_output(cmd),dtype='<f4')
    assert x.size==48000*2*length
    # Use identical amplitude mapping on every stem. 20 stereo bins per second.
    y=np.max(np.abs(x.reshape(20*length,-1)),axis=1)
    return np.sqrt(y)
def score():
    p=new(DEEP)
    write(p,40,59,'听见下一处',29,WHITE,'song',2)
    code(p,920,56,'FIVE STEMS    /    48 kHz    /    24 BIT',SAGE,11,'right')
    write(p,40,106,'把画面关掉。沙还在往脸上扑的时候，石阶下的海水已经能听到了。',17,WHITE,'song')
    rule(p,40,143,920,'44524f')
    def pos(t):return 140+10*t
    for t in (0,21,42,59,78):
        x=pos(t)
        p.draw_line((x,205),(x,485),color=col('52615b'),width=.5)
        code(p,x,184,f'{t//60:02d}:{t%60:02d}',OCHRE,10,'mid' if t<78 else 'right')
    for t,words in zip((10,31,50,68),chapters):
        write(p,pos(t),184,words[0],12,WHITE,'song',2,'mid')
    for j,(name,cn,_) in enumerate(GROUPS):
        y=232+56*j
        write(p,40,y+5,cn,13,WHITE)
        wave=waveform(name)
        rule(p,140,y,920,'45534f')
        v=[(140+.5*k+.25,y-h*27) for k,h in enumerate(wave)]
        v.extend((x,2*y-z) for x,z in v[::-1])
        color=('bed8d1','d5b98c','f4e6c8','98c1d4','baae9d')[j]
        p.draw_polyline(v,color=None,fill=col(color),closePath=True)
    for i,(t,line) in enumerate([
        ('33.63','第一声鸦鸣从穹顶传回来，近处扑翼还要再等约两秒。'),
        ('40.76','沙墙遮住视野，潮声提早一秒多进入。'),
        ('58.19','在画面完全沉下去之前，空气里的声音先闷下去。'),
        ('73.42','瓷瓶被碰了一下，水面只剩小浪和远处的瀑布声。')]):
        y=531+i*30
        code(p,40,y,t+' s',OCHRE,12)
        write(p,140,y,line,14,WHITE)
    page_no(p,7,True)
def main():
    front()
    for i in range(1 if ONLY else 4):plate(i)
    if not ONLY:
        register()
        score()
    DOC.set_metadata(dict(title='天低处 · 镜头手记',subject='Hollow Weather / Frame register and sound design'))
    DOC.set_toc([[1,name,i+1] for i,name in enumerate(['天低处',*[s[0] for s in chapters],'剪口','听见下一处'][:len(DOC)])])
    out=WORK/'layout.pdf' if DRAFT or ONLY else OUT/'Hollow-Weather-Notes.pdf'
    DOC.save(out,garbage=4,deflate=True,clean=True)
    DOC.close()
    with fitz.open(out) as book:
        for i,p in enumerate(book):
            txt=p.get_text()
            assert '天低处' in ''.join(txt.split()) and '\ufffd' not in txt,(i,txt)
            if not DRAFT:
                assert len(p.get_image_info())==[1,2,2,2,2,19,0][i]
            p.get_pixmap(matrix=fitz.Matrix(.8,.8)).save(str(WORK/f'p{i+1}.jpg'),jpg_quality=93)
    print(out,out.stat().st_size,flush=True)
if __name__=='__main__':main()
