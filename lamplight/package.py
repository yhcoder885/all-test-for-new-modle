"""Pack the project, input sound, and pre-rendered editable audio tracks."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os

os.chdir(Path(__file__).resolve().parent)
source = sorted(Path('.').glob('*.cpp')) + sorted(Path('.').glob('*.h'))
source += [Path(f) for f in ('README.md CREDITS.md .gitignore build make-film '
          'sample take master sound/field.m4a timeline.py verify.py mix.py package.py').split()]
assets = [Path('out') / f for f in (
          'events.csv timeline.csv Motion.csv Air.flac bed.wav weather.wav '
          'water.wav steps.wav').split()]
name = Path('out/Lamplight-V5-Project.zip')
with ZipFile(name,'w',compression=ZIP_DEFLATED,compresslevel=4) as archive:
    for p in source:
        archive.write(p,'Lamplight/'+str(p))
    for p in assets:
        archive.write(p,'Lamplight/session/'+p.name)
with ZipFile(name) as archive:
    assert archive.testzip() is None
    print(name, name.stat().st_size, len(archive.namelist()), 'verified')
