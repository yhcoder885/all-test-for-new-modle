from pathlib import Path
import json,sys
ff=json.loads((Path(sys.argv[1])/'frames.json').read_text())
last={}
for f in ff:last[f['code']]=f
for i,f in enumerate(last.values()):
 if len(sys.argv)>2 and str(i) not in sys.argv[2:]:continue
 print(i, f['code'], round(f['ms']),f['stats']['triangles']//1000, 'K tris',f['stats']['calls'],'draw')
 for p in f['p']:
  if p['dc'] < 4:continue
  print(' ',p['n'],round(p['ms']),p['tri']//1000,'K')
  print('   '+'\n   '.join('%-47s %4dK  %4dC %6dI %s'%(key,d['tri']/1000,d['draw'],d['inst'],d['sample'][:2]) for key,d in sorted(p['groups'].items(),key=lambda item:-item[1]['tri'])[:18]))
