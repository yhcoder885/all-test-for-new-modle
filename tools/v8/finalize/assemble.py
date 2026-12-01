"""Restore reviewed final model files from SHA-bound same-repository pieces."""
import gzip
import hashlib
import json
import re
import shutil
import struct
import tempfile
from pathlib import Path

LOCKED_BLEND = {"size": 33586682, "sha256": "f3805d1fd7c4ed46255a0da37e745f6d875947eae7cfe967c6411a004c177efb"}
BLOCK = 1 << 20
PART_LIMIT = 8_000_000
GLB_LIMIT = 90_000_000

def verify_record(row, kind):
    if not isinstance(row.get("size"), int) or row["size"] <= 0:
        raise ValueError(f"{kind} size is invalid")
    if re.fullmatch(r"[0-9a-f]{64}", row.get("sha256", "")) is None:
        raise ValueError(f"{kind} SHA-256 is invalid")

def verify_file(path, row):
    verify_record(row, path.name)
    with path.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    if path.stat().st_size != row["size"] or sha != row["sha256"]:
        raise ValueError(f"{path.name} failed verification")

def join(parts, directory, destination, filename):
    if not (1 <= len(parts) <= 15):
        raise ValueError(f"{filename}: invalid part count")
    with destination.open("xb") as out:
        for i, row in enumerate(parts):
            name = row.get("file")
            expected = filename(i)
            if name != expected or not 1 <= row.get("size", 0) <= PART_LIMIT:
                raise ValueError(f"Unexpected part {name!r} (wanted {expected!r})")
            f = directory / name
            verify_file(f, row)
            with f.open("rb") as stream:
                shutil.copyfileobj(stream, out, BLOCK)

def assemble(repo):
    assets = repo / "assets"
    base = assets / "v8_gate2_exact"
    transfer = repo / "tools/v8/finalize/transfer"
    manifest = json.loads((transfer / "manifest.json").read_text())
    if manifest.get("schema") != 1:
        raise ValueError("Unknown transfer schema")
    glb = manifest["glb"]
    verify_record(glb, "GLB")
    if not 24 <= glb["size"] < GLB_LIMIT:
        raise ValueError("Final GLB must be <90,000,000 bytes")
    blend = json.loads((base / "manifest.json").read_text())["assets"]["suzu_v8_gate2.blend"]
    if any(blend.get(k) != v for k, v in LOCKED_BLEND.items()):
        raise ValueError("Locked Blender fingerprint mismatch")

    # Verify both staged outputs before replacing either delivery path.
    with tempfile.TemporaryDirectory(dir=assets, prefix=".suzu-final-") as directory:
        temp = Path(directory)
        g = temp / "suzu_final.glb"
        join(glb["parts"], transfer, g, lambda i: f"suzu_final.glb.{i:03}.part")
        verify_file(g, glb)
        with g.open("rb") as f:
            if struct.unpack("<4sII", f.read(12)) != (b"glTF", 2, glb["size"]):
                raise ValueError("Invalid GLB header")
        z = temp / "signed.blend.gz"
        b = temp / "suzu_final.blend"
        join(blend["parts"], base, z, lambda i: f"suzu_v8_gate2.blend.gz.part{i + 1:03}")
        verify_file(z, blend["gzip"])
        with gzip.open(z, "rb") as stream, b.open("xb") as out:
            shutil.copyfileobj(stream, out, BLOCK)
        verify_file(b, LOCKED_BLEND)
        b.replace(assets / b.name)
        g.replace(assets / g.name)
    print(f"suzu_final.blend {LOCKED_BLEND['size']} B {LOCKED_BLEND['sha256']}")
    print(f"suzu_final.glb   {glb['size']} B {glb['sha256']}")

if __name__ == "__main__":
    assemble(Path(__file__).resolve().parents[3])
