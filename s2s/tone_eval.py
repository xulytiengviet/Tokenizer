"""Orthographic six-tone regression, independent of G2P outputs (not expert PER)."""
import json
import os
import sys
import unicodedata
from pathlib import Path
from sea_native import SEA

# Labels are derived from Vietnamese spelling, not from SEA-G2P.
MARKS={"\u0301":"sac","\u0300":"huyen","\u0309":"hoi","\u0303":"nga","\u0323":"nang"}
# SEA-G2P engine-specific notation, not universal phonetic transcription.
SUFFIX={"ɜ":"sac","2":"huyen","4":"hoi","5":"nga","6":"nang"}
WORDS=["ma","má","mà","mả","mã","mạ","mơ","mớ","mờ","mở","mỡ","mợ",
       "ba","bá","bà","bả","bã","bạ","cô","cố","cồ","cổ","cỗ","cộ",
       "hoa","hoá","hoà","hoả","hoã","hoạ","hóa","hòa","hỏa","hã","hạ"]

def orthographic_tone(word):
    marks=[MARKS[x] for x in unicodedata.normalize("NFD",word) if x in MARKS]
    if len(marks)>1:
        raise ValueError("not a single tone-bearing syllable")
    return marks[0] if marks else "ngang"

def engine_tone(phones):
    if len(phones.split())!=1:
        return "unresolved"
    marks=[SUFFIX[x] for x in phones if x in SUFFIX]
    return marks[0] if len(marks)==1 else "ngang" if not marks else "unresolved"

def evaluate(phonemize):
    cases=[]
    for w in WORDS:
        expected=orthographic_tone(w)
        actual=phonemize(w)
        observed=engine_tone(actual)
        cases.append(dict(text=w,expected=expected,actual=observed,phonemes=actual,match=expected==observed))
    return {"scope":"orthographic tone regression, not independently annotated phoneme corpus","cases":cases,"passed":sum(c["match"] for c in cases),"total":len(cases)}

if __name__=="__main__":
    with SEA(Path(sys.argv[1])) as engine:
        report=evaluate(engine.phonemize)
    Path(sys.argv[2]).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="cases"}))
    # Report-only exploratory set: discrepancies require human review.
