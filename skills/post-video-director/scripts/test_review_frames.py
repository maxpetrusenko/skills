#!/usr/bin/env python3
"""python3 -m unittest test_review_frames -v  (no model call: a fake claude binary)."""
import json, os, stat, tempfile, unittest
from pathlib import Path
import review_frames as rf


class Decide(unittest.TestCase):
    def test_ship_needs_clean_and_score(self):
        self.assertEqual(rf.decide(8, [{"severity": "minor"}], 1), "ship")
        self.assertEqual(rf.decide(6, [], 1), "rerender")

    def test_blocker_beats_a_high_score(self):
        self.assertEqual(rf.decide(10, [{"severity": "blocker"}], 1), "rerender")

    def test_second_round_weak_becomes_no_media(self):
        self.assertEqual(rf.decide(5, [{"severity": "major"}], 2), "no_media")
        self.assertEqual(rf.decide(8, [], 2), "ship")

    def test_parse_rejects_prose_and_partial_json(self):
        with self.assertRaises(ValueError):
            rf.parse("looks great to me")
        with self.assertRaises(ValueError):
            rf.parse('{"score": 9}')
        self.assertEqual(rf.parse('text {"score": 9, "defects": []} text')["score"], 9)


class Subscription(unittest.TestCase):
    def fake(self, source):
        d = tempfile.mkdtemp()
        p = Path(d) / "claude"
        lines = [{"type": "system", "subtype": "init", "apiKeySource": source},
                 {"type": "result", "result": '{"score": 9, "defects": []}'}]
        p.write_text("#!/bin/sh\ncat <<'E'\n" + "\n".join(json.dumps(x) for x in lines) + "\nE\n")
        p.chmod(p.stat().st_mode | stat.S_IEXEC)
        return str(p), d

    def test_api_key_run_is_discarded(self):
        rf.CLAUDE, d = self.fake("ANTHROPIC_API_KEY")
        with self.assertRaises(RuntimeError):
            rf.call_claude("x", d)

    def test_subscription_run_is_accepted(self):
        rf.CLAUDE, d = self.fake("none")
        self.assertEqual(rf.call_claude("x", d)["score"], 9)


if __name__ == "__main__":
    unittest.main()
