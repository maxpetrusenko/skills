import io, json, os, shutil, sys, tempfile, unittest, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import ci_watch

URL = "https://github.com/o/r/actions/runs/777/job/888"


def chk(name, bucket, link=URL):
    """Build a statusCheckRollup entry from a legacy bucket name."""
    if bucket == "pending":
        return {"__typename": "CheckRun", "name": name, "status": "IN_PROGRESS", "conclusion": "", "detailsUrl": link}
    concl = {"pass": "SUCCESS", "fail": "FAILURE", "skipping": "SKIPPED"}[bucket]
    return {"__typename": "CheckRun", "name": name, "status": "COMPLETED", "conclusion": concl, "detailsUrl": link}


def run_(name, status, conclusion="", link=URL):
    return {"__typename": "CheckRun", "name": name, "status": status, "conclusion": conclusion, "detailsUrl": link}


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.bin = tempfile.mkdtemp()
        shutil.copy(os.path.join(HERE, "fake_gh"), os.path.join(self.bin, "gh"))
        self.env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ["PATH"],
                        FAKE_GH_DIR=self.d, CI_WATCH_LOG_DIR=self.d + "/logs", HTTPS_PROXY="http://bad:1")
        self._old = dict(os.environ)
        os.environ.update(self.env)
        ci_watch.LOG_DIR = self.d + "/logs"
        ci_watch.NO_CHECKS_GRACE = 0

    def tearDown(self):
        os.environ.clear(); os.environ.update(self._old)
        shutil.rmtree(self.d); shutil.rmtree(self.bin)

    def fx(self, name, data):
        with open(os.path.join(self.d, name), "w") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def pr(self, c, rollup, n=1, base="main"):
        self.fx("pr_view.%d.json" % n, {"headRefOid": c * 40, "baseRefName": base, "statusCheckRollup": rollup})

    def go(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ci_watch.main(["--min-interval", "0.01", "--max-interval", "0.02"] + list(args))
        return code, buf.getvalue()

    def test_pass(self):
        self.pr("a", [chk("build", "pass"), chk("lint", "skipping")])
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 0); self.assertIn("CI PASS", out); self.assertIn("2 total", out)

    def test_fail_with_log(self):
        self.pr("b", [chk("build", "pass"), chk("test", "fail")])
        self.fx("log.1.txt", "\n".join("line %d" % i for i in range(100)) + "\n")
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 1)
        self.assertIn("FAIL test", out); self.assertIn(URL, out)
        self.assertIn("line 99", out); self.assertNotIn("line 50\n", out)
        self.assertIn("full log: " + self.d + "/logs", out)
        self.assertEqual(len(os.listdir(self.d + "/logs")), 1)

    def test_pending_then_pass(self):
        self.pr("c", [chk("build", "pending")], 1)
        self.pr("c", [chk("build", "pending")], 2)
        self.pr("c", [chk("build", "pass")], 3)
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 0)
        self.assertEqual(open(self.d + "/count.pr_view").read(), "3")

    def test_timeout(self):
        self.pr("d", [chk("build", "pending")])
        code, out = self.go("--pr", "5", "--timeout", "0.002")
        self.assertEqual(code, 2); self.assertIn("TIMEOUT", out); self.assertIn("1 pending", out)

    def test_superseded(self):
        self.pr("e", [chk("build", "pending")], 1)
        self.pr("f", [chk("build", "pending")], 2)
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 4); self.assertIn("SUPERSEDED", out); self.assertIn("ffffffffff", out)

    def test_gh_error(self):
        self.fx("error", "HTTP 401: bad credentials")
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 3); self.assertIn("CI ERROR", out); self.assertIn("401", out)

    def test_gh_missing(self):
        os.environ["PATH"] = "/nonexistent"
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 3); self.assertIn("gh not found", out)

    def test_output_caps(self):
        self.pr("9", [chk("job-" + "x" * 300 + str(i), "fail", URL + "?" + "y" * 500) for i in range(30)])
        self.fx("log.1.txt", "\n".join("E" * 500 for _ in range(500)))
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 1)
        self.assertLessEqual(len(out.encode()), 2048 + 1)
        head = out.split("--- last log")[0].rstrip()
        self.assertLessEqual(len(head.encode()), 1024)
        self.assertIn("full log:", out)

    def test_run_mode(self):
        self.fx("run_view.1.json", {"status": "completed", "conclusion": "success", "headSha": "1" * 40,
                                    "url": URL, "name": "ci", "jobs": [{"name": "j", "status": "completed",
                                                                         "conclusion": "success", "url": URL}]})
        code, out = self.go("--run", "777", "-R", "o/r")
        self.assertEqual(code, 0)

    def test_sha_mode_fail(self):
        self.fx("api.1.json", {"check_runs": [{"name": "t", "status": "completed", "conclusion": "failure",
                                               "html_url": URL}]})
        self.fx("log.1.txt", "boom\n")
        code, out = self.go("--sha", "abc1234567", "-R", "o/r")
        self.assertEqual(code, 1); self.assertIn("boom", out)

    def test_pr_url_parsed(self):
        self.pr("a", [chk("b", "pass")])
        code, out = self.go("--pr", "https://github.com/o/r/pull/12")
        self.assertEqual(code, 0); self.assertIn("PR #12", out)

    # --- regression: a not-final check must never yield a pass ---
    def test_queued_plus_success_not_pass(self):
        self.pr("1", [run_("verify", "QUEUED"), run_("route-contract", "COMPLETED", "SUCCESS")])
        code, out = self.go("--pr", "5", "--timeout", "0.002")
        self.assertEqual(code, 2); self.assertNotIn("CI PASS", out)
        self.assertIn("2 total, 1 pass, 0 fail, 1 pending", out)

    def test_requeued_after_failed_attempt(self):
        self.pr("2", [run_("verify", "QUEUED"), run_("unit", "COMPLETED", "SUCCESS")], 1)
        self.pr("2", [run_("verify", "COMPLETED", "FAILURE"), run_("unit", "COMPLETED", "SUCCESS")], 2)
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 1); self.assertIn("FAIL verify", out)

    def test_other_nonfinal_states_pending(self):
        for st in ("WAITING", "PENDING", "REQUESTED", "IN_PROGRESS", "QUEUED", ""):
            self.pr("3", [run_("a", st), run_("b", "COMPLETED", "SUCCESS")])
            code, out = self.go("--pr", "5", "--timeout", "0.002")
            self.assertEqual(code, 2, st); self.assertIn("1 pending", out)

    def test_completed_without_conclusion_is_pending(self):
        self.pr("3", [run_("a", "COMPLETED", "")])
        code, out = self.go("--pr", "5", "--timeout", "0.002")
        self.assertEqual(code, 2)

    def test_final_failures(self):
        for cc in ("CANCELLED", "TIMED_OUT", "STARTUP_FAILURE", "ACTION_REQUIRED", "STALE", "FAILURE"):
            self.pr("4", [run_("a", "COMPLETED", cc), run_("b", "COMPLETED", "SUCCESS")])
            code, out = self.go("--pr", "5")
            self.assertEqual(code, 1, cc); self.assertIn("1 fail", out)

    def test_skipped_neutral_pass(self):
        self.pr("5", [run_("a", "COMPLETED", "SKIPPED"), run_("b", "COMPLETED", "NEUTRAL"),
                      run_("c", "COMPLETED", "SUCCESS")])
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 0); self.assertIn("3 total, 3 pass", out)

    def test_cancelled_fails(self):
        self.pr("6", [run_("a", "COMPLETED", "CANCELLED")])
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 1)

    def test_status_context_states(self):
        ctx = lambda st: {"__typename": "StatusContext", "context": "ci/x", "state": st, "targetUrl": URL}
        for st, want in (("SUCCESS", 0), ("FAILURE", 1), ("ERROR", 1), ("PENDING", 2), ("EXPECTED", 2)):
            self.pr("7", [ctx(st)])
            code, out = self.go("--pr", "5", "--timeout", "0.002")
            self.assertEqual(code, want, st)

    def test_all_success_counts_every_check(self):
        self.pr("8", [run_(n, "COMPLETED", "SUCCESS") for n in ("unit", "route-contract", "route-contract", "verify")])
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 0); self.assertIn("4 total, 4 pass, 0 fail, 0 pending", out)

    def test_required_check_missing_is_pending(self):
        self.pr("1", [run_("unit", "COMPLETED", "SUCCESS")])
        self.fx("api_rules.1.json", [{"type": "required_status_checks", "parameters": {
            "required_status_checks": [{"context": "unit"}, {"context": "verify"}]}}])
        code, out = self.go("--pr", "5", "-R", "o/r", "--timeout", "0.002")
        self.assertEqual(code, 2); self.assertIn("2 total, 1 pass, 0 fail, 1 pending", out)

    def test_required_present_passes(self):
        self.pr("1", [run_("unit", "COMPLETED", "SUCCESS")])
        self.fx("api_rules.1.json", [{"type": "required_status_checks", "parameters": {
            "required_status_checks": [{"context": "unit"}]}}])
        code, out = self.go("--pr", "5", "-R", "o/r")
        self.assertEqual(code, 0)

    def test_required_unreadable_noted(self):
        self.pr("1", [run_("unit", "COMPLETED", "SUCCESS")])
        code, out = self.go("--pr", "5")
        self.assertEqual(code, 0); self.assertIn("required checks: unreadable", out)

    def test_no_checks_but_required_keeps_waiting(self):
        self.pr("1", [])
        self.fx("api_rules.1.json", [{"type": "required_status_checks", "parameters": {
            "required_status_checks": [{"context": "unit"}]}}])
        code, out = self.go("--pr", "5", "-R", "o/r", "--timeout", "0.002")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
