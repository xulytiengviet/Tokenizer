import hashlib
import tempfile
import unittest
from pathlib import Path
from sea_native import asset_list, verify
from linguistic_eval import distance, evaluate

class GateTests(unittest.TestCase):
    def test_assets(self):
        for key in ("windows-x86_64","linux-x86_64","darwin-arm64"):
            self.assertEqual(len(asset_list(key)),2)
        with self.assertRaises(RuntimeError):
            asset_list("unsupported")
    def test_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"asset"; p.write_bytes(b"abc")
            spec={"name":"asset","sha256":hashlib.sha256(b"abc").hexdigest()}
            verify(p,spec)
            p.write_bytes(b"abd")
            with self.assertRaises(RuntimeError):
                verify(p,spec)
    def test_distance(self):
        self.assertEqual(distance("ma","má"),1)
        self.assertEqual(distance(["a","b"],["b"]),1)
    def test_empty_corpus(self):
        with self.assertRaises(ValueError):
            evaluate([],lambda s:s)
    def test_metrics(self):
        row=dict(id="test",text="ma",reference="m1",dialect="north",reviewer="synthetic",license="test",source="test")
        r=evaluate([row],lambda s:"m2")
        self.assertEqual(r["metrics"]["north"]["codepoint_error_rate"],0.5)
        with self.assertRaises(ValueError):
            evaluate([row,row],lambda s:s)

if __name__ == "__main__":
    unittest.main()
