#!/usr/bin/env python3
"""python3 -m unittest test_visual_ledger -v"""
import json, tempfile, threading, unittest
from pathlib import Path
import visual_ledger as vl

CAT = {f"w{i}": {"id": f"w{i}", "status": "tested"} for i in range(14)}
CAT["pending"] = {"id": "pending", "status": "untested"}


def row(i, world=None, medium="image", subject=None):
    return {"post_id": f"p{i}", "world": world or f"w{i}", "medium": medium, "subject": subject or f"topic{i} thing{i}"}


class Rules(unittest.TestCase):
    def blocks(self, rows, **kw):
        a = dict(post_id="new", world="w13", medium="video", subject="fresh idea")
        a.update(kw)
        return vl.check(rows, CAT, **a)[0]

    def test_world_blocked_at_10_back_allowed_at_11_back(self):
        media = ["image", "video"]
        rows = [row(0)] + [row(i, medium=media[i % 2]) for i in range(1, 10)]
        self.assertTrue(any("world" in b for b in self.blocks(rows, world="w0")))
        rows = rows + [row(10, medium="recording")]
        self.assertEqual(self.blocks(rows, world="w0", medium="video"), [])

    def test_fourth_medium_in_a_row_blocked(self):
        rows = [row(i, medium="video") for i in range(3)]
        self.assertTrue(any("in a row" in b for b in self.blocks(rows)))
        self.assertEqual(self.blocks(rows[:2]), [])
        self.assertEqual(self.blocks(rows, medium="image"), [])

    def test_none_breaks_a_streak_and_is_never_blocked(self):
        rows = [row(0, medium="video"), row(1, medium="video"), row(2, medium="video"), row(3, world="none", medium="none")]
        self.assertEqual(self.blocks(rows), [])
        self.assertEqual(self.blocks(rows[:3], medium="none", world="none"), [])

    def test_same_subject_in_new_world_blocked(self):
        rows = [row(0, subject="delete record ok while dialog open")]
        self.assertTrue(any("subject" in b for b in self.blocks(rows, subject="dialog open while delete record ok")))
        self.assertEqual(self.blocks(rows, subject="voice clone word errors"), [])

    def test_rerender_ignores_own_row(self):
        rows = [row(0, world="w3", medium="video", subject="same idea here")]
        self.assertEqual(self.blocks(rows, post_id="p0", world="w3", subject="same idea here"), [])

    def test_unknown_world_and_medium_blocked(self):
        self.assertTrue(self.blocks([], world="nope"))
        self.assertTrue(self.blocks([], medium="gif"))

    def test_untested_world_warns_only(self):
        blocks, warns = vl.check([], CAT, "n", "pending", "video", "x y")
        self.assertEqual(blocks, [])
        self.assertTrue(warns)

    def test_palette_warns_only(self):
        blocks, warns = vl.check([dict(row(0), palette="ink")], CAT, "n", "w5", "video", "x y", "ink")
        self.assertEqual(blocks, [])
        self.assertTrue(any("palette" in w for w in warns))


class File(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.p = Path(self.d.name) / "sub" / "l.jsonl"

    def tearDown(self):
        self.d.cleanup()

    def test_missing_ledger_is_empty(self):
        self.assertEqual(vl.load_rows(self.p), [])

    def test_corrupt_ledger_fails_closed(self):
        self.p.parent.mkdir(parents=True)
        self.p.write_text('{"post_id":"a","world":"w1","medium":"video"}\nnot json\n')
        with self.assertRaises(vl.LedgerError):
            vl.load_rows(self.p)
        cat = Path(self.d.name) / "c.json"
        cat.write_text(json.dumps({"worlds": list(CAT.values())}))
        code = vl.main(["check", "--post-id", "n", "--world", "w2", "--medium", "video", "--subject", "x y",
                        "--ledger", str(self.p), "--catalog", str(cat)])
        self.assertEqual(code, 3)

    def test_record_blocks_and_is_idempotent(self):
        self.assertTrue(vl.record(self.p, CAT, "p1", "w1", "video", "alpha beta")[2])
        again = vl.record(self.p, CAT, "p1", "w1", "video", "alpha beta")
        self.assertFalse(again[2])
        self.assertEqual(again[0], [])
        blocked = vl.record(self.p, CAT, "p2", "w1", "image", "gamma delta")
        self.assertTrue(blocked[0])
        self.assertEqual(len(vl.load_rows(self.p)), 1)

    def test_concurrent_records_cannot_both_take_a_world(self):
        wins = []
        def go(i):
            if vl.record(self.p, CAT, f"p{i}", "w1", "video", f"subject{i} words{i}")[2]:
                wins.append(i)
        ts = [threading.Thread(target=go, args=(i,)) for i in range(8)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(wins), 1)


if __name__ == "__main__":
    unittest.main()
