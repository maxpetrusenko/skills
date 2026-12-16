#!/usr/bin/env python3
"""python3 -m unittest test_scorecard -v"""
import unittest
import scorecard as sc


def card(n=4, **kw):
    return {"scores": {d: n for d in sc.DIMS}, "why": {d: "source line" for d in sc.DIMS}, **kw}


class Verdict(unittest.TestCase):
    def test_threshold_is_28_of_40(self):
        low = card(3)
        low["scores"]["novelty"] = 5
        low["scores"]["proof"] = 5
        self.assertEqual(sc.verdict(low)["composite"], 28)
        self.assertTrue(sc.verdict(low)["pass"])
        low["scores"]["proof"] = 4
        self.assertFalse(sc.verdict(low)["pass"])

    def test_visual_blocker_beats_a_high_score(self):
        self.assertFalse(sc.verdict(card(5, visual_blocker="world-drift"))["pass"])

    def test_missing_dim_or_evidence_fails(self):
        c = card(5)
        del c["scores"]["hook"]
        self.assertFalse(sc.verdict(c)["pass"])
        c = card(5)
        c["why"]["proof"] = " "
        self.assertFalse(sc.verdict(c)["pass"])

    def test_out_of_range_and_inflating_dims_fail(self):
        c = card(4)
        c["scores"]["hook"] = 9
        self.assertFalse(sc.verdict(c)["pass"])
        c = card(3)
        c["scores"]["bonus"] = 20
        v = sc.verdict(c)
        self.assertEqual(v["composite"], 24)
        self.assertFalse(v["pass"])


if __name__ == "__main__":
    unittest.main()
