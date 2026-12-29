"""Offline contact folio. All images are the saved checks of the actual mesh."""
import base64,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
pages=[]
git='https://github.com/yhcoder885/all-test-for-new-modle'
repo=git+'/tree/feat/lumi-dragon-atelier/lumi'
raw='https://raw.githubusercontent.com/yhcoder885/all-test-for-new-modle/refs/heads/feat/lumi-dragon-atelier/lumi/output/'
def photo(path,w=650,h=640):
 data=(root/'qa'/path).read_bytes()
 mime='jpeg' if path.endswith('jpg') else 'png'
 return f'<img style="width:{w}px;height:{h}px" alt="{path}" src="data:image/{mime};base64,{base64.b64encode(data).decode()}">'
def pair(a,b,la,lb,w=317):
 return '<div class="pair">'+''.join('<figure>'+photo(f,w,w)+'<figcaption>'+label+'</figcaption></figure>' for f,label in ((a,la),(b,lb)))+'</div>'
def page(chapter,title,pictures,lines):
 n=len(pages)+1
 pages.append(f'<section><header><b>✧　白龙娘　 /　 A 版</b><span>{chapter}　 ·　 {n:02d}</span></header><h1>{title}</h1><main>{pictures}</main><article>{lines}</article><footer>原稿　ZipZipPipe　　 ·　　 三维改编　CC BY-NC-SA 4.0<a href="{repo}">工程与检查记录　↗</a></footer></section>')
page('角色原生渲染','白龙娘的日常',photo('Beauty.png',666,666),
 'Blender 4.3.2　 /　 Cycles　 /　 第 1 帧<br>'
 f'<a href="{raw}Pearl-360.zip">下载 360° 离线包　↗</a>　　<a href="{raw}study.mp4">看 14 秒环绕与招手　↗</a>')
page('原稿对照','正面、侧面和背面',photo('compare.jpg',660,600),
 '上排是 A 版原稿，下排是同一站姿的三个投影。保留略微垂下的眼睑和小嘴，双手依照侧稿自然下垂。<br>原稿前后两面的尾尖都朝画面右方。模型沿用正面方向，因此背面朝左。侧视的翼面较窄，尾部卷得更高。')
page('录屏机位','从四个角度回看',pair('side277.png','low275.png','侧脸　277.5° / +2°','侧仰　275° / −20°',303)+pair('under285.png','nape187.png','低机位　285° / −53°','后发　187.5° / +2°',303),
 '在离线页的说明里可直接切换这四个角度。停在第一帧，拖动镜头，观察鬓角、眼眶与下颌的连续轮廓。')
page('发扣与头发','固定发扣，分层梳理后发',pair('faceside.png','faceslope.png','侧视的鬓发和下颌','仰视的眼睑和耳缘',300)+pair('plait.png','nape187.png','头顶分束','后层卷发',300),
 '切换四台相机时，整套网格的顶点坐标相同。转头时发扣随头走，长发另有延迟。后发仍比原稿更密，遮住了部分翼根。')
page('服装与连接','手腕、裙褶与尾根',pair('trim.png','vent.png','袖口、手指与腰饰','后裙开口与尾根',306)+photo('wing-review.png',646,271),
 '两排翼缘局部各取连续五帧。对固定机位影片中两处翼缘做亮度筛查，残留候选变化最大为单个像素。<br>发束重叠、翼座、包边和镶件等连接区域允许有搭接。全段碰撞检查覆盖选定的部件组合，另做新动作需再次验证。')
page('面部动作','眼神、眨眼和微笑',photo('moods.png',650,325)+photo('expression-review.jpg',365,392),
 '上图是八组可混合的表情，下图取自动画。注意招手前的眼神转移、约第 243 帧的单眼眨眼和收手时的弯眼笑。')
page('动画镜头','从静候到招手',photo('study-review.jpg',590,649),
 '前 7 秒绕角色一圈，后 7 秒推近看眼睛、手腕和手指，再拉回全身。近景里角尖和裙摆会移出画框。<br>检查四肢全程动作请播放离线包内的 motion.mp4。')
page('使用与恢复','打开、分层和继续制作',photo('phone.jpg',650,352),
 f'<p><b>手机和平板</b>　解压 <a href="{raw}Pearl-360.zip">Pearl-360.zip</a>，用浏览器打开 index.html。选择部件可单看发型、骨骼与服装。如果设备不支持 WebGL，改开 light.html，在五种高度查看 288 个角度。</p>'
 f'<p><b>修改动作</b>　<a href="{raw}Pearl.blend">动画工程</a> 中第 1–168 帧为静候，169–336 帧为招手。选择 Face 可编辑表情。发束和衣摆已烘焙到骨骼，修改大动作后需要重新解算。另有 <a href="{raw}Pearl-Rig.blend">空白绑定底稿</a>。</p>'
 f'<p><b>恢复项目</b>　从 <a href="{repo}">专用分支</a> 取回 lumi 目录，打开 README.md 查看构建步骤。原图和角色改编适用 <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>，请署名、限非商业使用并以相同方式共享。</p>')
html='''<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><title>白龙娘 A 版 · 角色与动作检查图册</title><style>
@page{size:750px 1050px;margin:0}
*{box-sizing:border-box}body{margin:0;color:#31284d;font-family:"Noto Sans CJK SC",sans-serif;print-color-adjust:exact}
section{width:750px;height:1050px;position:relative;padding:37px 45px 30px;break-after:page}
section:last-child{break-after:auto}
header,footer{display:flex;align-items:center;justify-content:space-between;font-size:17px;color:#6b5b90}
header{border-bottom:1px solid #dcd6eb;padding-bottom:14px}
footer{position:absolute;bottom:25px;left:45px;width:660px;border-top:1px solid #dcd6eb;padding-top:11px;font-size:15px}
h1{margin:15px 0 16px;line-height:1.3;font-weight:700;font-size:35px;letter-spacing:1px}
main{display:flex;flex-direction:column;align-items:center;gap:8px}
img{display:block;object-fit:contain}
.pair{width:100%;display:flex;justify-content:space-around}
figure{margin:0;text-align:center}
figcaption{font-size:16px;color:#665787;line-height:1.55}
article{font-size:20px;line-height:1.68;margin-top:20px;color:#493e65;text-align:justify}
p{margin:0 0 18px}a{color:#6044a0;text-underline-offset:4px;font-weight:600}footer a{text-decoration:none}
</style>'''+''.join(pages)+'</html>'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--disable-gpu'])
 tab=browser.new_page(offline=True)
 tab.set_content(html)
 tab.evaluate('document.fonts.ready')
 assert tab.evaluate('Array.from(document.images).every(i=>i.naturalWidth>0)')
 margins=tab.evaluate("Array.from(document.querySelectorAll('section'),s=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('article').getBoundingClientRect().bottom)")
 print('clearance',margins,flush=True)
 assert min(margins)>6
 tab.pdf(path=str(root/'output/Pearl.pdf'),prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
 browser.close()
