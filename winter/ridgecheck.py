"""只提交地表与天空，用于在造镇前核对真实几何、天空和通行上界。实际曝光、阴影与相机仍来自游戏。"""
from labkit import offline,profile
from pathlib import Path
import sys
def restrict(code):
 code=code.replace('await warmWinter();','').replace('  reflectPond();','').replace('  reflectGlass();','')
 code=code.replace('  if (!captured) captureRoom();','').replace('    renderer.render(den, cam);','')
 code=code.replace('  renderer.render(scene, cam);','''{
   const range=window.perspectiveStudy||(window.perspectiveStudy=new T.Scene());
   if(!range.children.length){
     range.add(sky,snowRoad,...highEarth.terrain);
     if(typeof woodLine!=="undefined")range.add(woodLine);
   }
   renderer.render(range,cam);
  }''')
 return code
if __name__=='__main__':
 f,out,w,h,seq=sys.argv[1:6]
 with offline(f,int(w),int(h),before=restrict) as pg:profile(pg,f,Path(out),seq.split(';'),1)
