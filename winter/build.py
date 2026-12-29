"""python3 build.py [输出.html] [模块列表]。输出 --template 生成去除大型资源段的合并源码。"""
from pathlib import Path
import sys,runpy,re,json
root=Path(__file__).resolve().parent;src=root/'src'
def join(parts=None):
 s=(src/'base.in').read_text(encoding='utf-8')
 # 模型、树皮和烘焙数据都是不可修改的长串。先给它们编号，避免每次调整一行
 # 着色器都要扫描和复制数十 MB。最后一次替回，保留字节与原有构建一致。
 packed=[]
 def keep(value):
  packed.append(value)
  return '@@SNOWDATA_%d@@'%(len(packed)-1)
 spans=re.compile(r'[a-zA-Z0-9+/=]{3072,}')
 for name in (parts or ['actors','foliage','materials','core','hearth','alps','codec']):
  path=src/(name+'.py')
  if name=='baseline':continue
  if not path.exists():raise KeyError('模块不存在 '+name)
  s=runpy.run_path(str(path),init_globals={'pack_asset':keep})['apply'](s)
  if name in ('actors','foliage'):s=spans.sub(lambda m:keep(m[0]),s)
 return re.sub('@@SNOWDATA_([0-9]+)@@',lambda m:packed[int(m[1])],s)
def bundle(s):
 assert s.count('/*omitted*/')==3
 head,*slices=s.split('/*omitted*/')
 data=[head]
 for name,after in zip(['three.min','surfaces','sounds'],slices):
  source=(root/'assets'/(name+'.js')).read_text(encoding='utf-8')
  if name=='surfaces' and (m:=re.search(r'/\* COMPRESSED ([a-zA-Z0-9_,-]+) \*/',s)):
    drop=set(m[1].split(','))
    raw=json.JSONDecoder().raw_decode(source.split('=',1)[1])[0]
    source='const texfiles='+json.dumps({n:d for n,d in raw.items() if n not in drop},separators=(',',':'))+';'
  data.extend([source,after])
 return ''.join(data)
if __name__=='__main__':
 s=join(sys.argv[2:])
 arg=sys.argv[1] if len(sys.argv)>1 else root/'雪夜来信.html'
 if arg=='--template':(root/'game.in.html').write_bytes(s.encode('utf-8'))
 else:Path(arg).write_bytes(bundle(s).encode('utf-8'))
