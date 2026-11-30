"""Verify immutable source revisions, Cargo manifests and lock files before build."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
LOCK=json.loads((ROOT/"s2s/upstream.lock.json").read_text(encoding="utf-8"))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def verify_locks():
    for name in ("sea","b27"):
        item=LOCK[name]["cargoLock"]
        path=ROOT/item["path"]
        if digest(path)!=item["sha256"]:
            raise ValueError("lock digest mismatch: "+name)
        parsed=tomllib.loads(path.read_text(encoding="utf-8"))
        if parsed["version"]!=4:
            raise ValueError("unexpected Cargo lock version")
        for p in parsed["package"]:
            if "source" in p and (p["source"]!="registry+https://github.com/rust-lang/crates.io-index" or not re.fullmatch("[0-9a-f]{64}",p.get("checksum",""))):
                raise ValueError("unreviewed dependency source")
        if name=="sea":
            versions={p["name"]:p["version"] for p in parsed["package"]}
            if versions.get("crossbeam-epoch")!="0.9.20" or versions.get("memmap2")!="0.9.11":
                raise ValueError("security version mismatch")

def stage(sea,b27,upi):
    verify_locks()
    for name,path in (("sea",sea),("b27",b27),("upi",upi)):
        head=subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
        if head!=LOCK[name]["revision"]:
            raise ValueError("source revision mismatch: "+name)
        # Ignore generated lock files only, reject modified tracked source.
        dirty=subprocess.check_output(["git","-C",str(path),"diff","HEAD","--name-only"],text=True).splitlines()
        allowed={"Cargo.lock"} if name=="sea" else set()
        if set(dirty)-allowed:
            raise ValueError("dirty tracked source: "+name)
    for name,base in (("SEA",sea),("B27",b27/"native-rust")):
        expected=(ROOT/f"s2s/locks/{name}.Cargo.toml").read_text(encoding="utf-8")
        if (base/"Cargo.toml").read_text(encoding="utf-8")!=expected:
            raise ValueError("Cargo manifest mismatch: "+name)
        shutil.copyfile(ROOT/f"s2s/locks/{name}.Cargo.lock",base/"Cargo.lock")

if __name__=="__main__":
    if len(sys.argv)==1:
        verify_locks()
    elif len(sys.argv)==4:
        stage(*(Path(p).resolve() for p in sys.argv[1:]))
    else:
        raise SystemExit("usage: lock_gate.py [SEA_DIR B27_DIR UPI_DIR]")
    print("Immutable dependency gate PASS")
