"""Pack the project, input sound, and pre-rendered editable audio tracks."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import os
import hashlib
import tempfile

os.chdir(Path(__file__).resolve().parent)
source = sorted(Path('.').glob('*.cpp')) + sorted(Path('.').glob('*.h'))
source += [Path(f) for f in ('README.md CREDITS.md .gitignore build make-film '
          'sample take master screening whiteout.py colour.py sound/field.m4a timeline.py verify.py mix.py package.py').split()]
assets = [Path('out') / f for f in (
          'events.csv timeline.csv Motion.csv Air.flac bed.wav weather.wav '
          'water.wav steps.wav').split()]
source += [Path('editor')/name for name in ('assemble.py','Edit.mlt.in','Reference.mlt.in','profile','Cues.csv')]
name = Path('out/Lamplight-V6-Project.zip')
files = {str(p): p for p in source}
files.update({'session/'+p.name: p for p in assets})
def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1048576), b''):
        h.update(chunk)
    return h.hexdigest()

# Keep the last verified archive available even if packing or validation fails.
with tempfile.TemporaryDirectory(dir=name.parent) as folder:
    pending = Path(folder)/name.name
    hashes = {}
    with ZipFile(pending, 'w', compression=ZIP_DEFLATED, compresslevel=4) as archive:
        for path, local in files.items():
            with local.open('rb') as stream:
                hashes[path] = digest(stream)
            archive.write(local, 'Lamplight/'+path)
        checks = ''.join(f'{value}  {path}\n' for path,value in hashes.items())
        archive.writestr('Lamplight/SHA256SUMS', checks)
    with ZipFile(pending) as archive:
        assert archive.read('Lamplight/SHA256SUMS').decode() == checks
        for path,value in hashes.items():
            with archive.open('Lamplight/'+path) as stream:
                assert digest(stream) == value, path
    os.replace(pending,name)
print(name, name.stat().st_size, len(files), 'entries verified')
