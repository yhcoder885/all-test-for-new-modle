"""候选上传路径。选择经过画面对比的较大纹理为 UASTC，其他资源仍由平台解码器处理。"""
from pathlib import Path
import base64, json
here=Path(__file__).parent
assets=here.parent/'assets'
def apply(s):
 files=sorted((assets/'ktx').glob('*.ktx2'))
 if not files:return s
 def encoded(f):
  data=base64.b64encode(f.read_bytes()).decode('ascii')
  return globals().get('pack_asset',str)(data)
 header=(here/'codec.js').read_text()
 if 'function loadSurface(name' in s:
   # 红砖高度、粗糙度和石路凹凸本来只有一个通道。月影保存高低字节，着色器早已按 .rg 读出。
   header+="""
function linearDataLayout(texture,name){
 if(!renderer.capabilities.isWebGL2)return;
 switch(name){
  case 'red_brick_03-disp':case 'red_brick_03-rough':case 'stoneHeight':
    texture.format=T.RedFormat;
    break;
  case 'moonAtlas':texture.format=T.RGFormat;break;
 }
}
"""
   s=s.replace('t.wrapS = t.wrapT = T.RepeatWrapping;\n  t.anisotropy = onCPU?1:4;', 'linearDataLayout(t,name);\n  t.wrapS = t.wrapT = T.RepeatWrapping;\n  t.anisotropy = onCPU?1:4;')
   s=s.replace('texture.flipY=wrapped;','linearDataLayout(texture,name);\n texture.flipY=wrapped;')
 header=header.replace('/* @LIBRARY@ */',(assets/'basis/basis_transcoder.js').read_text())
 header=header.replace('/* @WASM@ */',encoded(assets/'basis/basis_transcoder.wasm'))
 header=header.replace('/* @FILES@ */',json.dumps({f.stem:encoded(f) for f in files},separators=(',',':')))
 where='function imageMap(name) {'
 assert s.count(where)==1
 # 构建工具读出此名单，避免同一视觉资源装两遍。材料使用的数据和接缝朝向保持一致。
 names='/* COMPRESSED '+','.join(f.stem for f in files)+' */'
 s=s.replace(where,names+'\n'+header+'\n'+where+'\n  if(encodedScans[name])return winterTextures.load(name,onCPU?1:4);')
 if 'function loadSurface(name' in s:
  for folder,pairs in [('walnut',[('walnutGrain','diff'),('walnutRelief','nor_gl'),('walnutPores','arm')]),('stone',[('stoneAl','diff'),('stoneN','nor_gl'),('stoneHeight','disp'),('stoneArm','arm')])]:
   for key,slot in pairs:
    k=folder+'-'+slot
    if k not in [f.stem for f in files]:continue
    m=s.find('loadSurface(\''+key+'\',')
    if m<0:continue
    s=s[:m]+f'pavements.{key}={{value:winterTextures.load("{k}",onCPU?1:6)}};'+s[s.index(');',m)+2:]
 return s+'\n<!--\nBasis Universal GPU Texture Compression, Apache License 2.0\n'+(assets/'basis/basis-license.txt').read_text()+'\n-->\n'
