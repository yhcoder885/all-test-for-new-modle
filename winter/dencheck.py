"""球外道具的单独检查台。与游戏相同的镜头和曝光，剥离小镇以检查承口内缘和玻璃反射，不能代替整片复验。"""
from labkit import offline,profile
from pathlib import Path
import sys

def separate(code):
    # 编译选中的 3D 层即可。保留透明、遮挡和深度缓冲。
    code=code.replace('await warmWinter();','').replace('  reflectPond();','').replace('  reflectGlass();','')
    code=code.replace('  renderer.render(scene, cam);', 'renderer.render(sky,cam);')
    return code
if __name__=='__main__':
    f,out,w,h,seq=sys.argv[1:6]
    with offline(f,int(w),int(h),before=separate) as pg:
        profile(pg,f,Path(out),seq.split(';'),1)
