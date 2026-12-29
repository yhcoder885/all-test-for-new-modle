from gear import *
P('actors_coats.js').write_text('const actorCoats='+json.dumps([makeBody(0),makeBody(1)],separators=(',',':'))+';')
