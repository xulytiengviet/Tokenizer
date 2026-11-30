"""Strict external PER evaluator with reviewer-specified inventory and independent labels."""
import argparse
import hashlib
import json
import unicodedata
from pathlib import Path
from linguistic_eval import distance
from sea_native import SEA

def segment(text, inventory):
    tokens=[]
    while text:
        if text[0].isspace():
            text=text[1:]
            continue
        matches=[x for x in inventory if text.startswith(x)]
        if not matches:
            raise ValueError("unmapped engine notation: "+repr(text[:16]))
        token=max(matches,key=len)
        tokens.append(token)
        text=text[len(token):]
    return tokens

def evaluate(rows, phonemize, protocol):
    inventory=protocol["inventory"]
    if not isinstance(inventory,list) or not inventory or any(not isinstance(x,str) or not x or any(c.isspace() for c in x) for x in inventory) or len(set(inventory))!=len(inventory):
        raise ValueError("invalid approved inventory")
    min_cases=protocol["minimum_per_region"]
    max_per=protocol["max_per"]
    if type(min_cases)!=int or min_cases<1 or not isinstance(max_per,(float,int)) or not 0<=max_per<=1:
        raise ValueError("invalid prespecified thresholds")
    regions={k:dict(cases=0,edits=0,phones=0) for k in ("north","central","south")}
    seen=set()
    texts=set()
    for row in rows:
        for k in ("id","text","dialect","reviewer","license","source"):
            if not isinstance(row.get(k),str) or not row[k].strip():
                raise ValueError("missing reference metadata")
        ref=row["reference_tokens"]
        if not isinstance(ref,list) or not ref or any(x not in inventory for x in ref):
            raise ValueError("invalid reference tokens")
        key=(row["dialect"],unicodedata.normalize("NFC",row["text"]))
        if row["id"] in seen or key in texts or row["dialect"] not in regions:
            raise ValueError("duplicate or invalid reference")
        seen.add(row["id"]);texts.add(key)
        got=segment(phonemize(key[1]),inventory)
        r=regions[key[0]]
        r["cases"]+=1;r["edits"]+=distance(ref,got);r["phones"]+=len(ref)
    for r in regions.values():
        r["per"]=r["edits"]/r["phones"] if r["phones"] else None
        r["pass"]=r["cases"]>=min_cases and r["per"] is not None and r["per"]<=max_per
    return {"regions":regions,"pass":all(r["pass"] for r in regions.values()),"scope":"reference-token error under supplied inventory; independent provenance and reviewer sign-off must be externally verified"}

def main():
    p=argparse.ArgumentParser()
    for name in ("corpus","protocol","assets","report"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    raw=a.corpus.read_bytes()
    protocol=json.loads(a.protocol.read_text(encoding="utf-8"))
    if hashlib.sha256(raw).hexdigest()!=protocol["corpus_sha256"]:
        raise ValueError("corpus hash mismatch")
    for field in ("reviewer","inventory_version","protocol_version"):
        if not isinstance(protocol.get(field),str) or not protocol[field].strip():
            raise ValueError("missing approved protocol metadata")
    rows=[json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
    with SEA(a.assets) as engine:
        result=evaluate(rows,engine.phonemize,protocol)
        result["engine"]=engine.version
    result["corpus_sha256"]=protocol["corpus_sha256"]
    result["protocol_sha256"]=hashlib.sha256(a.protocol.read_bytes()).hexdigest()
    a.report.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    if not result["pass"]:
        raise SystemExit("external reference gate failed")
if __name__=="__main__":
    main()
