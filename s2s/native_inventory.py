"""Hash deployed native artifacts and link them to the source SBOM.
This is an artifact inventory, not a binary reverse-engineering audit.
"""
import hashlib
import json
import sys
from pathlib import Path
from lock_gate import LOCK, verify_locks
from sea_native import platform_key, asset_list, verify

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def main():
    b27, assets, evidence=map(Path,sys.argv[1:])
    verify_locks()
    manifest=json.loads((assets/"build.json").read_text(encoding="utf-8"))
    lib, dictionary=asset_list(platform_key())
    if manifest["platform"]!=platform_key() or manifest["source_revision"]!=LOCK["sea"]["revision"] or manifest["lock_sha256"]!=LOCK["sea"]["cargoLock"]["sha256"] or manifest["library"]["name"]!=lib["name"]:
        raise ValueError("invalid SEA build metadata")
    verify(assets/lib["name"],manifest["library"])
    verify(assets/dictionary["name"],dictionary)
    paths=[("B27 executable",b27),("SEA-G2P shared library",assets/lib["name"]),("SEA dictionary",assets/dictionary["name"])]
    components=[]
    for name,p in paths:
        if not p.is_file():
            raise ValueError("missing native artifact")
        components.append({"type":"file","name":p.name,"bom-ref":name,"hashes":[{"alg":"SHA-256","content":sha(p)}],"properties":[{"name":"bila:bytes","value":str(p.stat().st_size)}]})
    report={"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"metadata":{"component":{"type":"application","name":"bila-native-artifacts","version":"1.0.0-rc4"},"properties":[{"name":"bila:scope","value":"artifact hashes linked to resolved source SBOM; binary dependency discovery not performed"},{"name":"bila:source-sbom-sha256","value":sha(evidence/"sbom.cdx.json")},{"name":"bila:platform","value":platform_key()}]},"components":components}
    (evidence/"native-artifacts.cdx.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("Native artifact identity gate PASS")
if __name__=="__main__":
    main()
