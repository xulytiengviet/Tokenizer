"""Produce source/dependency inventory and query OSV. Not an independent audit."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

def main():
    metadata, sea_metadata, cargo_lock, output = map(Path, sys.argv[1:])
    output.mkdir(parents=True, exist_ok=True)
    upstream = json.loads(Path(__file__).with_name("upstream.lock.json").read_text(encoding="utf-8"))
    components, queries, seen = [], [], set()
    for path in (metadata, sea_metadata):
        graph = json.loads(path.read_text(encoding="utf-8"))
        if not graph.get("resolve"):
            raise RuntimeError("cargo metadata missing resolved graph")
        active = {x["id"] for x in graph["resolve"]["nodes"]}
        for pkg in graph["packages"]:
            if pkg["id"] not in active or pkg["source"] is None:
                continue
            if not pkg["source"].startswith("registry+"):
                raise RuntimeError("unreviewed non-registry dependency")
            key = (pkg["name"], pkg["version"])
            if key in seen:
                continue
            seen.add(key)
            name, version = key
            components.append({"type":"library","name":name,"version":version,"purl":f"pkg:cargo/{name}@{version}"})
            queries.append({"package":{"name":name,"ecosystem":"crates.io"},"version":version})
    if not queries:
        raise RuntimeError("empty Rust dependency inventory")
    for key in ("sea", "upi", "b27"):
        item = upstream[key]
        components.append({"type":"library","name":key,"version":item["revision"],"externalReferences":[{"type":"vcs","url":item["repository"]}]})
    components.sort(key=lambda x:(x["name"], x["version"]))
    sbom = {"bomFormat":"CycloneDX","specVersion":"1.5","version":1,"metadata":{"component":{"type":"application","name":"bila-signal-ir","version":"1.0.0-rc3"},"properties":[{"name":"bila:scope","value":"resolved source inventory; not binary SBOM attestation"},{"name":"bila:b27-lock-sha256","value":hashlib.sha256(cargo_lock.read_bytes()).hexdigest()}]},"components":components}
    (output/"sbom.cdx.json").write_text(json.dumps(sbom,indent=2),encoding="utf-8")
    findings = []
    for start in range(0, len(queries), 100):
        batch = queries[start:start+100]
        req = Request("https://api.osv.dev/v1/querybatch",data=json.dumps({"queries":batch}).encode(),headers={"Content-Type":"application/json"},method="POST")
        with urlopen(req,timeout=60) as response:
            result = json.load(response)["results"]
        if len(result) != len(batch):
            raise RuntimeError("incomplete OSV response")
        for q, r in zip(batch,result):
            if r.get("vulns"):
                findings.append({"query":q,"vulnerabilities":r["vulns"]})
    (output/"osv.json").write_text(json.dumps({"queries":len(queries),"findings":findings},indent=2),encoding="utf-8")
    if findings:
        print(json.dumps(findings,indent=2))
        raise SystemExit("OSV vulnerabilities require review")

if __name__ == "__main__":
    main()
