"""Prepare local pinned source/cache once; subsequent builds require no network."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from lock_gate import LOCK, ROOT, stage

def run(*args, **kwargs):
    subprocess.run(args,check=True,**kwargs)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("prepare","build"))
    p.add_argument("directory",type=Path)
    a=p.parse_args()
    root=a.directory.resolve()
    root.mkdir(parents=True,exist_ok=True)
    paths={k:root/k for k in ("sea","b27","upi")}
    if a.mode=="prepare":
        for k,dest in paths.items():
            if not dest.exists():
                run("git","clone","--no-checkout",LOCK[k]["repository"],str(dest))
                run("git","-C",str(dest),"checkout","--detach",LOCK[k]["revision"])
        run("rustup","toolchain","install",LOCK["rustToolchain"],"--profile","minimal")
    stage(paths["sea"],paths["b27"],paths["upi"])
    cargo=["cargo","+"+LOCK["rustToolchain"]]
    env={**os.environ,"CARGO_HOME":str(root/"cargo-home")}
    manifests=[paths["b27"]/"native-rust/Cargo.toml",paths["sea"]/"Cargo.toml"]
    if a.mode=="prepare":
        for m in manifests:
            run(*cargo,"fetch","--locked","--manifest-path",str(m),env=env)
    else:
        env["CARGO_NET_OFFLINE"]="true"
        for i,m in enumerate(manifests):
            features=["--no-default-features","--features","capi"] if i else []
            run(*cargo,"build","--frozen","--release","--manifest-path",str(m),*features,env=env)
        run("python",str(ROOT/"s2s/prepare_patched_sea.py"),str(paths["sea"]),str(root/"sea-assets"))
        print("Local native build complete; use SEA_LOCAL_BUILD=1 and local UPI/B27 paths.")
if __name__=="__main__":
    main()
