"""Tests for release tools; invented values exercise code only, never linguistic evidence."""
import unittest
from lock_gate import verify_locks
from per_gate import evaluate, segment
from tone_eval import orthographic_tone, engine_tone

class ReleaseGateTests(unittest.TestCase):
    def test_frozen_locks(self):
        verify_locks()
    def test_tone_marks(self):
        self.assertEqual([orthographic_tone(x) for x in ["ma","má","mà","mả","mã","mạ"]],["ngang","sac","huyen","hoi","nga","nang"])
        self.assertEqual(orthographic_tone("hoà"),orthographic_tone("hòa"))
        self.assertEqual(engine_tone("mˈaːɜ"),"sac")
        self.assertEqual(engine_tone("mˈaː mˈaː"),"unresolved")
    def test_segment(self):
        self.assertEqual(segment("aː m",["a","aː","m"]),["aː","m"])
        with self.assertRaises(ValueError):
            segment("z",["a"])
    def test_per_missing_regions(self):
        p={"inventory":["a","m"],"minimum_per_region":1,"max_per":0}
        row={"id":"1","text":"x","dialect":"north","reviewer":"test only","license":"test only","source":"synthetic","reference_tokens":["m","a"]}
        self.assertFalse(evaluate([row],lambda _:"ma",p)["pass"])
        rows=[{**row,"id":str(i),"dialect":d} for i,d in enumerate(["north","central","south"])]
        self.assertTrue(evaluate(rows,lambda _:"ma",p)["pass"])
        self.assertFalse(evaluate(rows,lambda _:"a",p)["pass"])
        with self.assertRaises(ValueError):
            evaluate(rows+[rows[0]],lambda _:"ma",p)
if __name__=="__main__":
    unittest.main()
