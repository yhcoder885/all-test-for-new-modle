"""用游戏自己的布局、同一个随机种子和模型构建函数提取固体、发光窗和光源。无显示器构建。"""
from pathlib import Path
import sys,subprocess
script=Path(__file__).resolve().parent;root=script.parent
sys.path.insert(0,str(root))
from build import join
def dump(out,parts=None,kind='export'):
 s=join(parts or ['actors','foliage','materials','core','hearth','alps'])
 start=s.index('// 世界坐标')
 end=s.index('// 远近两层雪与暖白蒸汽')
 js=s[start:end].replace('function shade(x, z, r, col', 'console.log("layout seed",seed);function shade(x, z, r, col')
 # 只省略启动图像解码器。保留 Canvas 绘制回调，避免打乱任何涉及随机数的执行顺序。
 js=js.replace('/*omitted*/','const texfiles={};',1)
 stub=(script/'stub.cjs').read_text().replace('THREE_PATH',str(root/'assets/three.min.js'))
 program=stub+'\n'+js+'\n'+(script/(kind+'.js')).read_text()
 subprocess.run(['node','--max-old-space-size=3072','-',str(out)],input=program.encode(),check=True)
if __name__=='__main__':
 if '--den' in sys.argv:
    dump(Path(sys.argv[1]),['actors','foliage','materials','core','hearth'],'denExport')
 else:dump(Path(sys.argv[1]),sys.argv[2:])
