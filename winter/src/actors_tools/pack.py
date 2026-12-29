from pathlib import Path as P
P('actors_heads.js').write_text('const actorHeads=['+','.join(P('face%d.json'%j).read_text() for j in range(10))+'];')
