"""python3 preflight.py 雪夜来信.html。对实际待测页面的应用脚本做语法和嵌入资源检查。"""
from pathlib import Path
import sys,subprocess
def check(f):
 s=Path(f).read_text()
 assert '/*omitted*/' not in s
 t=s[s.index('// 世界坐标'):s.rindex('</script>')]
 r=subprocess.run(['node','--check','-'],input=t.encode(),stderr=subprocess.PIPE)
 if r.returncode:raise ValueError('\n'.join(l[:170] for l in r.stderr.decode().splitlines())[:1150])
 print('JS ok',f,s.count('data:image/'),'image URIs')
if __name__=='__main__':check(sys.argv[1])
