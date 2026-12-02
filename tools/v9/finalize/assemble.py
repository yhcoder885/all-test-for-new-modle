"""Install the two reviewed Suzu V9 binaries from branch-local transfer parts."""

import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
from tempfile import TemporaryDirectory

ASSETS = ("suzu_v9_gate1.blend", "suzu_v9_gate1.glb")
TRANSFER = Path("tools/v9/finalize/transfer")
PART_LIMIT = 16_000_000
FILE_LIMIT = 104_857_600
MAX_PARTS = 32  # 6 MB transport chunks need up to 18 parts for one file.
CHUNK_SIZE = 1_048_576
MANIFEST_LIMIT = 128 * 1024


def unique_object(items):
    fields = {}
    for key, value in items:
        if key in fields:
            raise ValueError("duplicate manifest key")
        fields[key] = value
    return fields


def expect_sha(value):
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ValueError("invalid SHA-256")


def folder(repo, path):
    current = repo
    for name in path.parts:
        current = current / name
        if not stat.S_ISDIR(current.lstat().st_mode):
            raise ValueError(f"{name}: expected a real directory")
    return current


def open_file(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"{path.name}: expected a regular file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    stream = os.fdopen(fd, "rb")
    if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
        stream.close()
        raise ValueError(f"{path.name}: expected a regular file")
    return stream


def read_manifest(transfer):
    with open_file(transfer / "manifest.json") as stream:
        raw = stream.read(MANIFEST_LIMIT + 1)
    if len(raw) > MANIFEST_LIMIT:
        raise ValueError("manifest is too large")
    doc = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(doc, dict) or set(doc) != {"schema", "assets"}
            or type(doc["schema"]) is not int or doc["schema"] != 1
            or not isinstance(doc["assets"], dict) or set(doc["assets"]) != set(ASSETS)):
        raise ValueError("expected schema 1 and the exact two V9 asset names")

    rows = doc["assets"]
    listed = {"manifest.json"}
    for name, row in rows.items():
        if not isinstance(row, dict) or set(row) != {"size", "sha256", "parts"}:
            raise ValueError(f"{name}: invalid asset row")
        size = row["size"]
        if type(size) is not int or not 12 <= size < FILE_LIMIT:
            raise ValueError(f"{name}: invalid file size (<104857600 bytes required)")
        expect_sha(row["sha256"])
        parts = row["parts"]
        if not isinstance(parts, list) or not 1 <= len(parts) <= MAX_PARTS:
            raise ValueError(f"{name}: invalid part count")
        total = 0
        for i, part in enumerate(parts):
            if not isinstance(part, dict) or set(part) != {"file", "size", "sha256"}:
                raise ValueError(f"{name}: invalid part row")
            expected = f"{name}.{i:03}.part"
            if part["file"] != expected:
                raise ValueError(f"{name}: unexpected part name at index {i}")
            size_part = part["size"]
            if type(size_part) is not int or not 1 <= size_part <= PART_LIMIT:
                raise ValueError(f"{expected}: invalid part size")
            expect_sha(part["sha256"])
            listed.add(expected)
            total += size_part
        if total != size:
            raise ValueError(f"{name}: part sizes do not add up to file size")
    if {entry.name for entry in transfer.iterdir()} != listed:
        raise ValueError("unexpected transfer entries (manifest and declared parts only)")
    return rows


def stage_one(transfer, staged, row):
    with staged.open("xb") as output:
        for part in row["parts"]:
            src = transfer / part["file"]
            part_hash = hashlib.sha256()
            length = 0
            with open_file(src) as input_stream:
                while block := input_stream.read(CHUNK_SIZE):
                    length += len(block)
                    if length > part["size"]:
                        raise ValueError(f"{src.name}: part bytes exceed the manifest size")
                    part_hash.update(block)
                    output.write(block)
            if length != part["size"] or part_hash.hexdigest() != part["sha256"]:
                raise ValueError(f"{src.name}: part bytes do not match manifest")
    with staged.open("rb") as stream:
        if (os.fstat(stream.fileno()).st_size != row["size"]
                or hashlib.file_digest(stream, "sha256").hexdigest() != row["sha256"]):
            raise ValueError(f"{staged.name}: assembled bytes do not match manifest")
    with staged.open("rb") as stream:
        head = stream.read(12)
    if staged.suffix == ".glb":
        if struct.unpack("<4sII", head) != (b"glTF", 2, row["size"]):
            raise ValueError(f"{staged.name}: invalid GLB header")
    elif not head.startswith((b"BLENDER", b"\x28\xb5\x2f\xfd", b"\x1f\x8b")):
        raise ValueError(f"{staged.name}: invalid Blender header")


def existing_identical(target, row):
    try:
        stream = open_file(target)
    except FileNotFoundError:
        return False
    with stream:
        if (os.fstat(stream.fileno()).st_size != row["size"]
                or hashlib.file_digest(stream, "sha256").hexdigest() != row["sha256"]):
            raise ValueError(f"{target.name}: different existing target (not overwritten)")
    return True


def install_pair(assets, staged, rows):
    added = []
    try:
        for name in ASSETS:
            target = assets / name
            try:
                # No-clobber publish from a complete same-filesystem temporary file.
                os.link(staged / name, target)
            except FileExistsError:
                if not existing_identical(target, rows[name]):
                    raise ValueError(f"{name}: target changed during installation")
            else:
                added.append(target)
    except BaseException:
        for target in reversed(added):
            try:
                if os.path.samestat(target.lstat(), (staged / target.name).stat()):
                    target.unlink()
            except FileNotFoundError:
                pass
        raise


def assemble(repo):
    transfer = folder(repo, TRANSFER)
    assets = folder(repo, Path("assets"))
    rows = read_manifest(transfer)
    for name in ASSETS:
        existing_identical(assets / name, rows[name])
    with TemporaryDirectory(dir=assets, prefix=".suzu-v9-") as temp:
        staged = Path(temp)
        for name in ASSETS:
            stage_one(transfer, staged / name, rows[name])
        install_pair(assets, staged, rows)
    for name in ASSETS:
        print(f"{name} {rows[name]['size']} {rows[name]['sha256']}")


if __name__ == "__main__":
    try:
        assemble(Path(__file__).resolve().parents[3])
    except (OSError, ValueError) as exc:
        print(f"Suzu V9 assembly: {exc}", file=sys.stderr)
        raise SystemExit(1)
