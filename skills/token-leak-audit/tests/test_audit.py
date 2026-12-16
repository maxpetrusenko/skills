import os, sys, unittest, tempfile, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import audit  # noqa: E402
from trace_parsers import detect, parse  # noqa: E402

def write(p, t):
    with open(p, "w") as f:
        f.write(t)


FX = os.path.join(HERE, "fixtures")


class Args:
    top = 5; break_tokens = 10000; ctx_threshold = 150000; big_result = 2000; trivial_out = 300


def run(name):
    rep = audit.build([os.path.join(FX, name)], Args)
    return rep["sessions"][0]


class TestFormats(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(detect(os.path.join(FX, "claude.jsonl")), "claude")
        self.assertEqual(detect(os.path.join(FX, "codex.jsonl")), "codex")
        self.assertEqual(detect(os.path.join(FX, "generic.jsonl")), "generic")

    def test_claude_totals_dedupe_and_bad_lines(self):
        s = run("claude.jsonl")
        self.assertEqual(s["turns"], 5)  # split assistant lines merged
        self.assertEqual((s["input"], s["cache_read"], s["cache_write"]), (30, 25900, 21800))
        self.assertEqual(s["bad_lines"], 1)
        self.assertEqual(s["first_turn_prefix"], 1010)

    def test_codex_totals_and_dup_token_count(self):
        s = run("codex.jsonl")
        self.assertEqual(s["turns"], 4)
        self.assertEqual((s["input"], s["cache_read"], s["output"]), (1600, 3300, 200))
        self.assertEqual(list(s["models"]), ["gpt-5.6-sol"])

    def test_generic_estimates(self):
        s = run("generic.jsonl")
        self.assertTrue(s["estimated_usage"])
        self.assertEqual(s["turns"], 4)
        self.assertEqual(s["models"].get("gpt-5"), 1)
        self.assertGreater(s["output"], 10)


class TestDetectors(unittest.TestCase):
    def test_cache_break(self):
        b = run("claude.jsonl")["cache_breaks"]
        self.assertEqual([x["turn"] for x in b], [3])
        self.assertEqual(b[0]["cache_write"], 20000)

    def test_oversized_tool_output(self):
        s = run("claude.jsonl")
        top = s["top_tool_results"][0]
        self.assertEqual((top["turn"], top["tokens"], top["remaining_turns"]), (0, 5000, 4))
        self.assertEqual(top["reread_tokens"], 20000)
        self.assertEqual(s["oversized_results"], 1)

    def test_duplicate_calls(self):
        d = run("claude.jsonl")["duplicate_calls"]
        self.assertEqual((d[0]["tool"], d[0]["count"]), ("Read", 3))
        self.assertEqual(run("generic.jsonl")["duplicate_calls"][0]["count"], 3)
        self.assertEqual(run("codex.jsonl")["duplicate_calls"][0]["count"], 4)

    def test_error_run(self):
        self.assertEqual(run("claude.jsonl")["error_runs"][0]["length"], 3)
        self.assertEqual(run("codex.jsonl")["error_runs"][0]["length"], 3)
        self.assertEqual(run("generic.jsonl")["error_runs"], [])

    def test_trivial_expensive(self):
        t = run("claude.jsonl")["trivial_expensive_turns"]
        self.assertEqual(t["count"], 4)  # opus turns 0..3 each one short read-only call
        self.assertEqual(run("generic.jsonl")["trivial_expensive_turns"]["count"], 1)  # gpt-5 + one search

    def test_context_threshold(self):
        a = Args(); a.ctx_threshold = 20000
        s = audit.build([os.path.join(FX, "claude.jsonl")], a)["sessions"][0]
        self.assertTrue(s["over_context_threshold"])


class TestRobustness(unittest.TestCase):
    def test_garbage_and_empty(self):
        with tempfile.TemporaryDirectory() as d:
            write(os.path.join(d, "a.jsonl"), '[1,2]\n{"type":"assistant","message":5}\nnull\n{"payload":3}\n')
            write(os.path.join(d, "b.jsonl"), "")
            rep = audit.build([d], Args)
            self.assertEqual(rep["summary"]["sessions"], 0)

    def test_report_redacts_and_truncates(self):
        with tempfile.TemporaryDirectory() as d:
            rows = [{"role": "assistant", "content": "x", "tool_name": "web", "tool_input": {"q": "api_key=sk-SECRET12345678 " + "z" * 200}}] * 3
            write(os.path.join(d, "g.jsonl"), "\n".join(json.dumps(r) for r in rows))
            out = audit.render(audit.build([d], Args), Args)
            self.assertNotIn("SECRET12345678", out)
            dup = audit.build([d], Args)["sessions"][0]["duplicate_calls"][0]
            self.assertLessEqual(len(dup["input"]), 80)

    def test_redact_covers_common_secret_shapes(self):
        # built by concatenation so no literal secret sits in the source
        samples = ["AKIA" + "IOSFODNN7EXAMPLE", "github_pat_" + "11ABCDEFG0abcdefghijkl", "gho_" + "abcdefghijklmnop1234",
                   "ghp_" + "abcdefghij1234", "sk-ant-" + "api03-abcdefghijkl", "Bearer " + "abc.def",
                   "postgres://user:" + "pw123@host/db", "eyJhbGciOiJIUzI1NiJ9." + "eyJzdWIiOiIxMjM0NTY3ODkwIn0." + "abcdef",
                   "-----BEGIN " + "PRIVATE KEY-----", "Authorization: Basic " + "dXNlcjpwYXNz",
                   "AWS_SECRET_ACCESS_KEY=" + "wJalrXUtnFEMIK7MDENG"]
        for v in samples:
            secret = v.split("=")[-1] if "=" in v and "://" not in v else v.split(": ")[-1].split(" ")[-1]
            out = audit.redact("run " + v + " now")
            self.assertNotIn(secret, out, v[:12])

    def test_render_and_json(self):
        rep = audit.build([FX], Args)
        self.assertEqual(rep["summary"]["sessions"], 3)
        self.assertIn("# Token Leak Audit", audit.render(rep, Args))
        json.dumps(rep)


if __name__ == "__main__":
    unittest.main()
