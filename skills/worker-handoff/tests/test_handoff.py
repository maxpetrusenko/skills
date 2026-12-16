import os, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import handoff

GOOD = """# Handoff: demo
Status: done
Repo: {repo}
Written: 2026-10-05 10:00

## Task / goal
Add feature X.

## Current state
Done and committed.

## Decisions (with why)
- Used A - cheaper than B.

## Relevant files and paths
- `{repo}/a.txt` - the file
- `b/new.txt` (new)

## Commits / PR / SHA
- `{sha}` init
- PR: none; pushed: no

## Tests and results
- `pytest` -> 3 pass

## Unresolved
- none

## Next recommended action
Open a PR.
"""


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.repo = os.path.join(self.d, "r")
        os.makedirs(self.repo)
        run = lambda *a: subprocess.run(["git", "-C", self.repo, *a], check=True, capture_output=True)
        run("init", "-q")
        Path(self.repo, "a.txt").write_text("x")
        run("add", ".")
        run("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init")
        self.sha = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
        self.f = os.path.join(self.d, "h.md")

    def write(self, s):
        Path(self.f).write_text(s)

    def good(self):
        return GOOD.format(repo=self.repo, sha=self.sha)

    def test_good(self):
        self.write(self.good())
        self.assertEqual(handoff.validate(self.f), ([], []))

    def test_missing_field(self):
        self.write(self.good().replace("## Unresolved\n- none\n\n", ""))
        errs, _ = handoff.validate(self.f)
        self.assertTrue(any("Unresolved" in e for e in errs))

    def test_placeholder_field(self):
        self.write(self.good().replace("Open a PR.", "<next step>"))
        errs, _ = handoff.validate(self.f)
        self.assertTrue(any("Next recommended" in e for e in errs))

    def test_oversize_hard(self):
        self.write(self.good() + "x" * 4200)
        errs, _ = handoff.validate(self.f)
        self.assertTrue(any("hard limit" in e for e in errs))

    def test_oversize_warn_only(self):
        self.write(self.good() + "x" * 2100)
        errs, warns = handoff.validate(self.f)
        self.assertEqual(errs, [])
        self.assertTrue(warns)

    def test_bad_path(self):
        self.write(self.good().replace("a.txt", "nope.txt"))
        errs, _ = handoff.validate(self.f)
        self.assertTrue(any("nope.txt" in e for e in errs))

    def test_bad_sha(self):
        self.write(self.good().replace(self.sha, "deadbeefdeadbeef"))
        errs, _ = handoff.validate(self.f)
        self.assertTrue(any("SHA does not resolve" in e for e in errs))

    def test_cli_exit_codes(self):
        self.write(self.good())
        py = [sys.executable, handoff.__file__]
        self.assertEqual(subprocess.run(py + ["validate", self.f], capture_output=True).returncode, 0)
        self.write("# nothing")
        self.assertNotEqual(subprocess.run(py + ["validate", self.f], capture_output=True).returncode, 0)

    def test_template_fails_validation(self):
        self.write(handoff.TEMPLATE.format(slug="x"))
        errs, _ = handoff.validate(self.f)
        self.assertTrue(errs)

    def test_receipt_size_and_path(self):
        big = self.good().replace("Add feature X.", "Z" * 6000).replace("Done and committed.", "Y" * 6000)
        self.write(big)
        r = handoff.receipt(self.f)
        self.assertLessEqual(len(r.encode()), 2048)
        self.assertIn(self.f, r)

    def test_receipt_small(self):
        self.write(self.good())
        r = handoff.receipt(self.f)
        self.assertLessEqual(len(r.encode()), 2048)
        self.assertIn("Status: done", r)


if __name__ == "__main__":
    unittest.main()
