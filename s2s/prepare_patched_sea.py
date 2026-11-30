"""Stage a trusted CI-built C ABI with verified dictionary and lock provenance."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from sea_native import LOCK, asset_list, platform_key, verify

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    source, out = map(lambda p: Path(p).resolve(), sys.argv[1:])
    actual = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if actual != LOCK["revision"]:
        raise RuntimeError("unexpected source commit")
    key = platform_key()
    lib, dictionary = asset_list(key)
    filename = {"linux-x86_64":"libsea_g2p_rs.so","windows-x86_64":"sea_g2p_rs.dll","darwin-arm64":"libsea_g2p_rs.dylib"}[key]
    built = source / "target" / "release" / filename
    data = source / "python" / "sea_g2p" / dictionary["name"]
    verify(data, dictionary)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(built, out / lib["name"])
    shutil.copyfile(data, out / dictionary["name"])
    shutil.copyfile(source / "Cargo.lock", out / "SEA.Cargo.lock")
    manifest = {"source_revision":actual,"platform":key,"lock_sha256":digest(out/"SEA.Cargo.lock"),"library":{"name":lib["name"],"sha256":digest(out/lib["name"])}}
    (out/"build.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")

if __name__ == "__main__":
    main()
