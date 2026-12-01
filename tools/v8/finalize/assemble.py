"""Assemble both exact V8 release binaries from verified branch-local transfer parts."""
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

ASSETS = ("suzu_final.blend", "suzu_final.glb")
SHOWCASE = ("previews/final/game_locomotion_showcase_1080p.mp4",
            "previews/v8_gate2/game_locomotion_showcase_1080p.mp4")
PART_LIMIT = 8_000_000
FILE_LIMIT = 35_000_000

def check_sha(s):
    if re.fullmatch(r"[0-9a-f]{64}", s or "") is None:
        raise ValueError("Invalid SHA-256")

def fingerprint(p):
    with p.open("rb") as raw:
        return hashlib.file_digest(raw, "sha256").hexdigest()

def verify_file(path, row):
    check_sha(row["sha256"])
    if path.stat().st_size != row["size"] or fingerprint(path) != row["sha256"]:
        raise ValueError(f"{path.name}: bytes do not match review manifest")

def stage_one(transfer, out, row, prefix=None):
    if not isinstance(row["size"], int) or not 8 < row["size"] < FILE_LIMIT:
        raise ValueError("R36 final file must be <35,000,000 bytes")
    parts = row["parts"]
    if not 1 <= len(parts) <= 5:
        raise ValueError("Unexpected part count")
    with out.open("xb") as stream:
        for i, p in enumerate(parts):
            expected = f"{prefix or out.name}.{i:03}.part"
            if p["file"] != expected or not 1 <= p["size"] <= PART_LIMIT:
                raise ValueError("Unexpected part name or size")
            source = transfer / expected
            verify_file(source, p)
            with source.open("rb") as readable:
                shutil.copyfileobj(readable, stream, 1024 * 1024)
    verify_file(out, row)
    with out.open("rb") as raw:
        head = raw.read(12)
    if out.suffix == ".glb":
        if struct.unpack("<4sII", head) != (b"glTF", 2, row["size"]):
            raise ValueError("Invalid GLB header")
    elif out.suffix == ".mp4":
        if head[4:8] != b"ftyp":
            raise ValueError("Invalid showcase MP4 header")
    elif not head.startswith((b"BLENDER", b"\x28\xb5\x2f\xfd", b"\x1f\x8b")):
        raise ValueError("Invalid Blender header")
    print(out.name, row["size"], row["sha256"])

def assemble(repo):
    transfer = repo / "tools/v8/finalize/transfer"
    manifest = json.loads((transfer / "manifest.json").read_text())
    schema = manifest.get("schema")
    expected = {"schema", "assets"} | ({"showcase"} if schema == 3 else set())
    if schema not in (2, 3) or set(manifest) != expected or set(manifest["assets"]) != set(ASSETS):
        raise ValueError("Use the two-file R36 manifest")
    rows = manifest["assets"]
    assets = repo / "assets"
    for name in ASSETS:
        check_sha(rows[name]["base_sha256"])
        if fingerprint(assets/name) != rows[name]["base_sha256"]:
            raise ValueError(f"Unexpected source asset {name}")
    if schema == 3:
        media = manifest["showcase"]
        check_sha(media["base_sha256"])
        for name in SHOWCASE:
            if fingerprint(repo/name) != media["base_sha256"]:
                raise ValueError(f"Unexpected showcase base {name}")
    # Corrupt transport parts must leave both existing direct binaries in place.
    with tempfile.TemporaryDirectory(dir=assets, prefix=".suzu-review-") as tmp:
        p = Path(tmp)
        for name in ASSETS:
            stage_one(transfer, p/name, rows[name])
        if schema == 3:
            video = p/"showcase.mp4"
            stage_one(transfer, video, media, prefix="v81_showcase")
            mirror = p/"showcase_mirror.mp4"
            shutil.copyfile(video, mirror)
            verify_file(mirror, media)
        for name in ASSETS:
            (p/name).replace(assets/name)
        if schema == 3:
            video.replace(repo/SHOWCASE[0])
            mirror.replace(repo/SHOWCASE[1])

if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[3]
    manifest = json.loads((repo/"tools/v8/finalize/transfer/manifest.json").read_text())
    assemble(repo)
    if manifest["schema"] == 3:
        # The existing assembly job commits the index after installing the native pair.
        subprocess.run(["git", "add", "--", *SHOWCASE], cwd=repo, check=True)
