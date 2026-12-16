#!/usr/bin/env python3
"""Deterministic CI watcher. Polls gh internally (zero LLM tokens), exits on a terminal state.

Exit: 0 all pass | 1 failure | 2 timeout | 3 error | 4 superseded by new push.
Stdout on exit = compact summary (header <=1KB, total <=2KB).
"""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.request, urllib.error

LOG_DIR = os.environ.get("CI_WATCH_LOG_DIR", "/tmp/ci-watch")
HEAD_CAP, TOTAL_CAP = 1024, 2048
NO_CHECKS_GRACE = float(os.environ.get("CI_WATCH_NO_CHECKS_GRACE", "90"))


class WatchError(Exception):
    pass


def gh(args, timeout=60):
    env = dict(os.environ, GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1")
    for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        env[k] = ""
    try:
        p = subprocess.run(["gh"] + args, capture_output=True, text=True, env=env, timeout=timeout)
    except FileNotFoundError:
        raise WatchError("gh not found on PATH")
    except subprocess.TimeoutExpired:
        raise WatchError("gh timed out: " + " ".join(args[:3]))
    return p.returncode, p.stdout, p.stderr


def gh_json(args):
    rc, out, err = gh(args)
    if rc != 0 and not out.strip():
        raise WatchError("gh %s: %s" % (" ".join(args[:3]), err.strip()[:300]))
    try:
        return json.loads(out)
    except ValueError:
        raise WatchError("gh %s: bad JSON: %s" % (" ".join(args[:3]), (out or err).strip()[:200]))


def parse_pr(val):
    m = re.match(r"https?://[^/]+/([^/]+/[^/]+)/pull/(\d+)", val)
    return (m.group(2), m.group(1)) if m else (val, None)


class Target:
    """snapshot() -> (head_sha, [ {name, bucket, link} ])"""
    def __init__(self, a):
        self.repo = a.repo
        self.label = ""
        if a.pr:
            self.kind = "pr"
            self.pr, r = parse_pr(a.pr)
            self.repo = self.repo or r
            self.label = "PR #" + self.pr
        elif a.run:
            self.kind, self.run = "run", a.run
            self.label = "run " + a.run
        else:
            self.kind, self.sha = "sha", a.sha
            self.label = "sha " + a.sha[:10]
        self.r = ["-R", self.repo] if self.repo else []
        self.req_note = ""

    def snapshot(self):
        if self.kind == "pr":
            # statusCheckRollup lists every check run and status context. `gh pr checks`
            # collapses reruns and can drop a re-queued check, so it is not used here.
            d = gh_json(["pr", "view", self.pr, "--json", "headRefOid,baseRefName,statusCheckRollup"] + self.r)
            checks = [rollup_check(c) for c in (d.get("statusCheckRollup") or [])]
            if not hasattr(self, "required"):
                self.required, self.req_note = required_checks(self.repo, d.get("baseRefName"))
            seen = {c["name"] for c in checks}
            for name in sorted(self.required - seen):
                checks.append(dict(name=name, bucket="pending", link=""))
            return d["headRefOid"], checks
        if self.kind == "run":
            d = gh_json(["run", "view", self.run, "--json", "status,conclusion,headSha,url,name,jobs"] + self.r)
            if d.get("status") != "completed":
                return d.get("headSha"), [dict(name=d.get("name", "run"), bucket="pending", link=d.get("url", ""))]
            jobs = d.get("jobs") or []
            checks = [dict(name=j.get("name", "?"), bucket=_conc(j.get("conclusion")),
                           link=j.get("url", "")) for j in jobs if j.get("status") == "completed"]
            if not checks or _conc(d.get("conclusion")) == "fail" and not any(c["bucket"] == "fail" for c in checks):
                checks = [dict(name=d.get("name", "run"), bucket=_conc(d.get("conclusion")), link=d.get("url", ""))]
            return d.get("headSha"), checks
        repo = self.repo
        if not repo:
            repo = gh_json(["repo", "view", "--json", "nameWithOwner"])["nameWithOwner"]
        d = gh_json(["api", "repos/%s/commits/%s/check-runs?per_page=100" % (repo, self.sha)])
        checks = []
        for c in d.get("check_runs", []):
            b = "pending" if c.get("status") != "completed" else _conc(c.get("conclusion"))
            checks.append(dict(name=c.get("name", "?"), bucket=b, link=c.get("html_url", "")))
        return self.sha, checks


def rollup_check(c):
    """One statusCheckRollup entry -> {name, bucket, link}. Anything not final is pending."""
    link = c.get("detailsUrl") or c.get("targetUrl") or ""
    if c.get("__typename") == "StatusContext" or ("context" in c and "status" not in c):
        st = (c.get("state") or "").upper()
        b = "pass" if st == "SUCCESS" else "fail" if st in ("FAILURE", "ERROR") else "pending"
        return dict(name=c.get("context", "?"), bucket=b, link=link)
    if (c.get("status") or "").upper() != "COMPLETED":
        b = "pending"
    else:
        b = _conc((c.get("conclusion") or "").lower())
    return dict(name=c.get("name", "?"), bucket=b, link=link)


def required_checks(repo, base):
    """Required status check names for the base branch -> (set, note). Note is set when unreadable."""
    if not base:
        return set(), "required checks: unknown (no base branch)"
    if not repo:
        try:
            repo = gh_json(["repo", "view", "--json", "nameWithOwner"])["nameWithOwner"]
        except WatchError:
            return set(), "required checks: unreadable"
    names, readable = set(), False
    rc, out, err = gh(["api", "repos/%s/rules/branches/%s" % (repo, base)])
    if rc == 0:
        try:
            for r in json.loads(out):
                if r.get("type") == "required_status_checks":
                    for x in (r.get("parameters") or {}).get("required_status_checks") or []:
                        names.add(x.get("context"))
            readable = True
        except (ValueError, AttributeError, TypeError):
            pass
    rc, out, err = gh(["api", "repos/%s/branches/%s/protection/required_status_checks" % (repo, base)])
    if rc == 0:
        try:
            d = json.loads(out)
            names.update(d.get("contexts") or [])
            names.update(x.get("context") for x in d.get("checks") or [])
            readable = True
        except (ValueError, AttributeError, TypeError):
            pass
    names.discard(None)
    if not readable:
        return set(), "required checks: unreadable (listed checks only)"
    return names, ""


def _conc(c):
    if c in ("success", "neutral"):
        return "pass"
    if c == "skipped":
        return "skipping"
    if c in ("failure", "timed_out", "startup_failure", "action_required", "cancelled", "stale"):
        return "fail"
    return "pending"


FINAL = ("pass", "skipping", "fail", "cancel")


def classify(checks):
    # any bucket that is not a known final state counts as pending
    b = [c["bucket"] if c["bucket"] in FINAL else "pending" for c in checks]
    if any(x in ("fail", "cancel") for x in b):
        # fail fast only once nothing is pending, so the summary is complete
        return "fail" if not any(x == "pending" for x in b) else "pending"
    if any(x == "pending" for x in b):
        return "pending"
    return "pass"


def failed_log(link, repo):
    """Return (tail text, saved path) for the failing check's run."""
    m = re.search(r"/actions/runs/(\d+)", link or "")
    if not m:
        return "", ""
    args = ["run", "view", m.group(1), "--log-failed"]
    j = re.search(r"/job/(\d+)", link)
    if j:
        args = ["run", "view", "--job", j.group(1), "--log-failed"]
    if repo:
        args += ["-R", repo]
    rc, out, err = gh(args, timeout=90)
    text = out if out.strip() else err
    if not text.strip():
        return "", ""
    os.makedirs(LOG_DIR, exist_ok=True)
    path = os.path.join(LOG_DIR, "%s-%d.log" % (m.group(1), int(time.time())))
    with open(path, "w") as f:
        f.write(text)
    lines = [re.sub(r"\x1b\[[0-9;]*m", "", l)[:200] for l in text.splitlines() if l.strip()]
    return "\n".join(lines[-20:]), path


def cap(s, n):
    b = s.encode("utf-8", "replace")
    return s if len(b) <= n else b[: n - 12].decode("utf-8", "ignore") + "\n[truncated]"


def summarize(state, label, sha, checks, repo, note=""):
    n_fail = [c for c in checks if c["bucket"] in ("fail", "cancel")]
    head = ["CI %s: %s%s" % (state.upper(), label, (" @" + sha[:10]) if sha else "")]
    if note:
        head.append(note)
    head.append("checks: %d total, %d pass, %d fail, %d pending" % (
        len(checks), sum(c["bucket"] in ("pass", "skipping") for c in checks), len(n_fail),
        sum(c["bucket"] not in FINAL for c in checks)))
    for c in n_fail[:8]:
        head.append("FAIL %s [%s] %s" % (c["name"][:80], c["bucket"], c["link"][:160]))
    if len(n_fail) > 8:
        head.append("... +%d more failing" % (len(n_fail) - 8))
    out = cap("\n".join(head), HEAD_CAP)
    if n_fail:
        try:
            tail, path = failed_log(n_fail[0]["link"], repo)
        except WatchError:
            tail, path = "", ""
        if tail:
            room = TOTAL_CAP - len(out.encode()) - 120
            body = cap(tail, max(room, 200)) if len(tail.encode()) > room else tail
            out += "\n--- last log lines of first failing job ---\n" + body
            out += "\nfull log: " + path
    return cap(out, TOTAL_CAP)


def deploy_ok(url, expect):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ci-watch"})
        with urllib.request.urlopen(req, timeout=20) as r:
            code, body = r.status, r.read(200000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        code, body = e.code, ""
    except Exception as e:
        return False, "deploy unreachable: %s" % str(e)[:100]
    if expect is None:
        return 200 <= code < 400, "deploy HTTP %d" % code
    if expect.isdigit():
        return code == int(expect), "deploy HTTP %d (want %s)" % (code, expect)
    return expect in body, "deploy HTTP %d, text %s" % (code, "found" if expect in body else "missing")


def notify(text):
    first = text.splitlines()[0]
    try:
        if shutil.which("terminal-notifier"):
            subprocess.run(["terminal-notifier", "-title", "ci-watch", "-message", first], timeout=10)
        elif shutil.which("osascript"):
            msg = first.replace("\\", "").replace('"', "'")
            subprocess.run(["osascript", "-e", 'display notification "%s" with title "ci-watch"' % msg], timeout=10)
    except Exception:
        pass


def _rn(t):
    return getattr(t, "req_note", "")


def run(a):
    t = Target(a)
    start = time.time()
    deadline = start + a.timeout * 60
    delay = a.min_interval
    first_sha = None
    state, checks, sha = "pending", [], None
    while True:
        sha, checks = t.snapshot()
        if t.kind == "pr":
            if first_sha is None:
                first_sha = sha
            elif sha != first_sha:
                return 4, summarize("superseded", t.label, first_sha, checks, t.repo,
                                    "new push: head now %s; relaunch watcher" % (sha or "?")[:10])
        if not checks and time.time() - start >= NO_CHECKS_GRACE and t.kind != "run":
            return 0, summarize("pass", t.label, sha, checks, t.repo,
                                "; ".join(x for x in ("no checks reported", _rn(t)) if x))
        state = classify(checks) if checks else "pending"
        if state == "fail":
            return 1, summarize("fail", t.label, sha, checks, t.repo)
        if state == "pass":
            break
        if time.time() >= deadline:
            return 2, summarize("timeout", t.label, sha, checks, t.repo, "after %.4g min" % a.timeout)
        time.sleep(min(delay, max(0, deadline - time.time())))
        delay = min(delay * 1.5, a.max_interval)
    note = ""
    if a.deploy_url:
        while True:
            ok, msg = deploy_ok(a.deploy_url, a.expect)
            note = msg
            if ok:
                break
            if time.time() >= deadline:
                return 2, summarize("timeout", t.label, sha, checks, t.repo, "checks pass but " + msg)
            time.sleep(min(delay, max(0, deadline - time.time())))
            delay = min(delay * 1.5, a.max_interval)
    return 0, summarize("pass", t.label, sha, checks, t.repo, "; ".join(x for x in (note, _rn(t)) if x))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--pr")
    g.add_argument("--run")
    g.add_argument("--sha")
    p.add_argument("-R", "--repo")
    p.add_argument("--timeout", type=float, default=40, help="minutes (default 40)")
    p.add_argument("--deploy-url")
    p.add_argument("--expect", help="HTTP status or body substring")
    p.add_argument("--notify", action="store_true")
    p.add_argument("--min-interval", type=float, default=15)
    p.add_argument("--max-interval", type=float, default=60)
    a = p.parse_args(argv)
    try:
        code, text = run(a)
    except WatchError as e:
        code, text = 3, "CI ERROR: " + cap(str(e), 800)
    except Exception as e:  # never hang or crash silently
        code, text = 3, "CI ERROR: %s: %s" % (type(e).__name__, str(e)[:500])
    print(text)
    if a.notify:
        notify(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
