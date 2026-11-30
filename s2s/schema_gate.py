"""Independent JSON Schema + S2S1 wire golden vector gate."""
import hashlib
import json
import struct
from pathlib import Path
from jsonschema import Draft202012Validator

schema = json.loads(Path(__file__).with_name("ir.schema.json").read_text(encoding="utf-8"))
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
source = "ma má mà mả mã mạ"
ir = dict(schema="bila.signal.ir/1.0", language="vi", source=source, cqn=source,
          cvss="fixture", phonemes="m1 m2 m3 m4 m5 m6",
          engine=dict(id="sea-g2p", version="fixture",
                      revision="1de2886ca46782ec6a5c9f29d0a2a4a6ed5479e6",
                      dialect="unspecified"),
          transport="upi-space-az/utf8-byte-pair-v1")
validator.validate(ir)
for invalid in [dict(ir, extra=True), dict(ir, phonemes=""), dict(ir, language="en"),
                dict(ir, schema="bila.signal.ir/2.0"), dict(ir, engine=dict(ir["engine"], revision="bad"))]:
    assert not validator.is_valid(invalid)
raw = json.dumps(ir, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
header = b"S2S1" + bytes([0]) + struct.pack(">I", len(raw))
frame = header + hashlib.sha256(header + raw).digest() + raw
assert hashlib.sha256(frame).hexdigest() == "9d2271d04b1ed8359e333855aea47d52386a49b75e633672e03748d85c420fad"
print("Draft 2020-12 schema and independent Python wire vector PASS")
