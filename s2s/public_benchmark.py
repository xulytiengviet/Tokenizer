"""Public reference comparison: raw IPA codepoint disagreement, NOT PER."""
import hashlib
import json
import sys
import unicodedata as ud
from pathlib import Path
from urllib.request import urlopen
from linguistic_eval import distance
from sea_native import SEA

REV="049405b810de2c896f71ad378d7d00a1491f5b45"
URL=f"https://huggingface.co/datasets/undertheseanlp/uts2025_vietipa/resolve/{REV}/train/metadata.jsonl"

def compare(rows, phonemize):
    if len(rows)!=50:
        raise ValueError("expected 50 published samples")
    exact=edits=units=0
    for row in rows:
        ref=ud.normalize("NFC",row["ipa"])
        word=ud.normalize("NFC",row["word"])
        if not ref.strip() or not word.strip():
            raise ValueError("empty reference")
        pred=ud.normalize("NFC",phonemize(word))
        exact+=int(ref==pred)
        edits+=distance(ref,pred)
        units+=len(ref)
    return {"samples":len(rows),"exact_raw":exact,"reference_codepoints":units,"edit_distance":edits,"raw_codepoint_error_rate":edits/units,"scope":"different IPA/engine conventions; not PER, not certification"}

def main():
    if len(sys.argv) not in (3,4):
        raise SystemExit("usage: public_benchmark.py SEA_ASSETS REPORT [LOCAL_METADATA]")
    if len(sys.argv)==4:
        raw=Path(sys.argv[3]).read_bytes()
    else:
        with urlopen(URL,timeout=30) as r:
            raw=r.read(65537)
    if len(raw)>65536:
        raise ValueError("metadata limit")
    rows=[json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    with SEA(Path(sys.argv[1])) as engine:
        report=compare(rows,engine.phonemize)
        report["engine"]=engine.version
    report.update(source=URL,metadata_sha256=hashlib.sha256(raw).hexdigest(),license="Apache-2.0",dialect="north (dataset card)",audio="gTTS; not evaluated")
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
if __name__=="__main__":
    main()
