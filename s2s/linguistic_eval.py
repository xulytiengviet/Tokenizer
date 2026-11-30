"""Evaluate external reference labels; never generate references from SEA-G2P."""
import argparse
import json
import unicodedata
from pathlib import Path
from sea_native import SEA

def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        next_row = [i]
        for j, y in enumerate(b, 1):
            next_row.append(min(row[j] + 1, next_row[-1] + 1, row[j-1] + (x != y)))
        row = next_row
    return row[-1]

def evaluate(rows, phonemize):
    seen = set()
    totals = {}
    for row in rows:
        required = ("id", "text", "reference", "dialect", "reviewer", "license", "source")
        if any(not isinstance(row.get(k), str) or not row[k].strip() for k in required):
            raise ValueError("missing independent reference metadata")
        if row["id"] in seen or row["dialect"] not in ("north", "central", "south"):
            raise ValueError("duplicate ID or invalid dialect")
        seen.add(row["id"])
        ref = row["reference"]
        got = phonemize(unicodedata.normalize("NFC", row["text"]))
        entry = totals.setdefault(row["dialect"], dict(cases=0, exact=0, edits=0, units=0, syllable_edits=0, syllables=0))
        entry["cases"] += 1
        entry["exact"] += int(ref == got)
        entry["edits"] += distance(ref, got)
        entry["units"] += len(ref)
        entry["syllable_edits"] += distance(ref.split(), got.split())
        entry["syllables"] += len(ref.split())
    if not seen:
        raise ValueError("no independently annotated records")
    for v in totals.values():
        v["codepoint_error_rate"] = v["edits"] / v["units"]
        v["space_token_error_rate"] = v["syllable_edits"] / v["syllables"]
        v["exact_rate"] = v["exact"] / v["cases"]
    return {"status":"evaluated-not-certified", "metrics":totals, "note":"Space-token and codepoint error rates are NOT phoneme error rate (PER). Human review and an agreed phoneme inventory remain required."}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("corpus", type=Path)
    p.add_argument("assets", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    rows = [json.loads(line) for line in a.corpus.read_text(encoding="utf-8").splitlines() if line.strip()]
    with SEA(a.assets) as engine:
        report = evaluate(rows, engine.phonemize)
    a.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
