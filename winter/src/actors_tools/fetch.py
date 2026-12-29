"""Manually fetch the optional upstream inputs for rebuilding the local character assets."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--download",action="store_true",help="Fetch missing CC0 inputs from the hosts listed in sources.json")
args=parser.parse_args()
manifest=json.loads((root/"sources.json").read_text())
for path, data in manifest.items():
    target=(root/path).resolve()
    if not target.is_relative_to(root):
        raise ValueError(path)
    if not target.exists() and args.download:
        if not data["url"].startswith(("https://raw.githubusercontent.com/makehumancommunity/","https://files.makehumancommunity.org/asset_packs/")):
            raise ValueError(data["url"])
        target.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(data["url"], timeout=60) as response:
            content=response.read()
        if hashlib.sha256(content).hexdigest()!=data["sha256"]:
            raise ValueError("Upstream file changed, existing files left intact: "+path)
        target.write_bytes(content)
    if not target.is_file():
        raise FileNotFoundError(str(target)+" missing. Read README.md before downloading the optional source pack.")
    with target.open("rb") as stream:
        digest = hashlib.file_digest(stream,"sha256").hexdigest()
    if digest!=data["sha256"]:
        raise ValueError("Mismatch: "+path)
    print("verified",path)
