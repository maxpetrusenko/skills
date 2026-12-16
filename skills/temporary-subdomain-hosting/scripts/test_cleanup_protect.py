#!/usr/bin/env python3
"""Fake-cmdline tests: protected --token / llm / gemma4 never candidates; quick tunnel still is."""
import importlib.util, json, tempfile, time, unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("c", Path(__file__).with_name("cleanup_tmp_hosts.py"))
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

TOK = "cloudflared tunnel run --token FAKETOKEN"
QUICK = "cloudflared tunnel --url http://127.0.0.1:9999"
TEMP = "cloudflared tunnel --config /Users/maxsmacmini/.hermes/tmp-hosts/demo/config.yml run demo"


class T(unittest.TestCase):
    def test_token_never_candidate(self):
        self.assertFalse(c.cmd_is_candidate(TOK))
        self.assertFalse(c.cmd_is_candidate(TOK + " /x/tmp-hosts/demo"))
        self.assertFalse(c.cmd_is_candidate(QUICK + " --token FAKE"))

    def test_protected_hosts_in_cmd(self):
        self.assertFalse(c.cmd_is_candidate("cloudflared tunnel --url http://127.0.0.1:1 llm.maxpetrusenko.com"))
        self.assertFalse(c.cmd_is_candidate("x tmp-hosts gemma4.maxpetrusenko.com"))

    def test_quick_tunnel_matches(self):
        self.assertFalse(c.cmd_is_candidate(QUICK))  # bare quick tunnel: refused (pid reuse safety)
        self.assertTrue(c.cmd_is_candidate(TEMP))
        self.assertTrue(c.cmd_is_candidate("python3 basic_auth_touch_proxy.py --listen 127.0.0.1:9120"))

    def test_bare_tunnel_no_match(self):
        self.assertFalse(c.cmd_is_candidate("cloudflared tunnel run somename"))

    def test_safe_kill_never_signals_token(self):
        c.pid_cmd = lambda pid: TOK
        killed = []
        orig = c.os.kill; c.os.kill = lambda *a: killed.append(a)
        try:
            self.assertIn("refused", c.safe_kill(4242, dry_run=False))
        finally:
            c.os.kill = orig
        self.assertEqual(killed, [])

    def test_state_with_protected_host_refused(self):
        for host in ("llm.maxpetrusenko.com", "gemma4.maxpetrusenko.com"):
            with tempfile.TemporaryDirectory() as td:
                d = Path(td) / "x"; d.mkdir()
                (d / "state.json").write_text(json.dumps(
                    {"name": "x", "url": f"https://{host}", "ttl_hours": 1, "created_at": "2020-01-01T00:00:00Z",
                     "cloudflared_pid": 4242}))
                c.pid_cmd = lambda pid: TEMP
                killed = []
                orig = c.os.kill; c.os.kill = lambda *a: killed.append(a)
                import io, contextlib
                try:
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        import sys; sys.argv = ["x", "--root", td, "--dry-run"]; c.main()
                finally:
                    c.os.kill = orig
                self.assertEqual(killed, [])
                self.assertTrue((d / "state.json").exists())
                self.assertIn("refused", out.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
