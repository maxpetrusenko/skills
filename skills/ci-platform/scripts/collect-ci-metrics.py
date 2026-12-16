#!/usr/bin/env python3
"""Accumulating CI/deploy-lane metrics collector (read-only, GitHub API via gh).

This is the SAME collector that produced the reference numbers in
`references/HANDBOOK.md` (identical-tree rate, per-class verify medians, proof-skip share, flake
retry rate) plus a waste block. It appends to a JSON store, so repeated runs accumulate and every
metric is re-derived from the store rather than from memory.

Usage:
  collect-ci-metrics.py <owner/repo> [--limit 25] [--store ci-metrics.json]
      [--trunk main] [--pr-workflow "Application PR Verification"]
      [--build-workflow-prefix "Build & Push Image"] [--candidate-prefix gitea-mq/]
      [--waste]

Definitions used by --waste (state them when quoting the number, or the number is meaningless):
  failed_verify_min  = verify-job minutes in runs whose conclusion is failure/cancelled
  retry_extra_min    = verify-job minutes in runs with run_attempt > 1 (the retry re-runs the gate)
  total waste        = the sum; a retry that also failed is counted in both (upper bound)
  per-landing waste  = total waste / distinct trunk landings in the store

Notes that save time:
  * classify runs by NAME + EVENT + head_branch; the run list's `head_branch` is where the queue's
    candidate prefix shows up.
  * one jobs call per run, cached in the store forever — a re-run then costs a couple of calls.
  * steps are filtered to the ones that actually ran, so the proof-skip path cannot pollute the
    medians (its steps are `skipped`).
  * never trust a narrow window: the reference lane read 12% retries on a 17-run slice and 4.5% over
    133 runs.
"""
import argparse
import json
import os
import statistics as st
import subprocess
from datetime import datetime

# Clear proxies for the CLI call; a set HTTP(S)_PROXY breaks gh/API traffic from some boxes.
ENV = {**os.environ, "HTTPS_PROXY": "", "HTTP_PROXY": ""}
HEAVY_STEPS = ("Install dependencies", "Unit tests", "Typecheck", "Lint", "Build")


def gh(path):
    p = subprocess.run(["gh", "api", path], capture_output=True, text=True, env=ENV)
    if p.returncode != 0:
        return None
    try:
        return json.loads(p.stdout)
    except Exception:
        return None


def ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def dur(a, b):
    x, y = ts(a), ts(b)
    return None if (x is None or y is None) else round(y - x, 1)


def jobs_of(repo, run_id):
    out = []
    for j in (gh(f"repos/{repo}/actions/runs/{run_id}/jobs") or {}).get("jobs", []):
        steps = [{"name": s.get("name"), "conclusion": s.get("conclusion"),
                  "sec": dur(s.get("started_at"), s.get("completed_at"))}
                 for s in j.get("steps", [])]
        out.append({"name": j.get("name"), "conclusion": j.get("conclusion"),
                    "sec": dur(j.get("started_at"), j.get("completed_at")),
                    "runner": j.get("runner_name"), "steps": steps})
    return out


def med(vals):
    vals = [v for v in vals if v]
    return (len(vals), st.median(vals) / 60, min(vals) / 60, max(vals) / 60) if vals else (0, 0, 0, 0)


def step_sec(run, step, ran_only=True):
    for j in run.get("jobs", []):
        if j["name"] != "verify":
            continue
        for s in j.get("steps", []):
            if s["name"] == step:
                if ran_only and (s.get("conclusion") != "success" or not s.get("sec")):
                    return None
                return s["sec"]
    return None


def verify_sec(run):
    for j in run.get("jobs", []):
        if j["name"] == "verify":
            return j.get("sec")
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo", help="owner/repo")
    ap.add_argument("--limit", type=int, default=25, help="runs per class to fetch")
    ap.add_argument("--store", default="ci-metrics.json")
    ap.add_argument("--trunk", default="main")
    ap.add_argument("--pr-workflow", default="Application PR Verification")
    ap.add_argument("--build-workflow-prefix", default="Build & Push Image")
    ap.add_argument("--candidate-prefix", default="gitea-mq/")
    ap.add_argument("--waste", action="store_true", help="print the waste block too")
    a = ap.parse_args()

    db = {"landings": {}, "runs": {}, "trunk_commits_scanned": 0, "non_merge_pushes": []}
    if os.path.exists(a.store):
        db.update(json.load(open(a.store)))

    commits = gh(f"repos/{a.repo}/commits?sha={a.trunk}&per_page=100") or []
    db["trunk_commits_scanned"] = len(commits)
    db["non_merge_pushes"] = [c["sha"][:8] for c in commits if len(c.get("parents", [])) < 2]
    for c in commits:
        if len(c.get("parents", [])) != 2 or c["sha"] in db["landings"]:
            continue
        head = c["parents"][1]["sha"]
        hc = gh(f"repos/{a.repo}/commits/{head}") or {}
        ht = (hc.get("commit", {}).get("tree") or {}).get("sha")
        lt = c["commit"]["tree"]["sha"]
        db["landings"][c["sha"]] = {
            "when": c["commit"]["committer"]["date"], "head": head, "head_tree": ht,
            "landed_tree": lt, "identical": ht == lt,
            "msg": c["commit"]["message"].split("\n")[0][:72]}

    counts = {"pr": 0, "cand": 0, "trunk": 0}
    for r in (gh(f"repos/{a.repo}/actions/runs?per_page=100") or {}).get("workflow_runs", []):
        name, ev, br = r["name"], r.get("event"), r.get("head_branch") or ""
        if name == a.pr_workflow and ev == "pull_request":
            klass = "pr"
        elif name.startswith(a.build_workflow_prefix) and ev == "push" and br.startswith(a.candidate_prefix):
            klass = "cand"
        elif name.startswith(a.build_workflow_prefix) and ev == "push" and br == a.trunk:
            klass = "trunk"
        else:
            continue
        if counts[klass] >= a.limit:
            continue
        counts[klass] += 1
        rec = db["runs"].setdefault(str(r["id"]), {})
        rec.update({"klass": klass, "name": name, "attempt": r.get("run_attempt"),
                    "branch": br, "head_sha": r.get("head_sha"), "created": r.get("created_at"),
                    "conclusion": r.get("conclusion")})
        if "jobs" not in rec:
            rec["jobs"] = jobs_of(a.repo, r["id"])

    json.dump(db, open(a.store, "w"), indent=1, sort_keys=True)

    ident = [v for v in db["landings"].values() if v.get("identical") is not None]
    n_same = sum(1 for v in ident if v["identical"])
    print(f"landings={len(db['landings'])} identical_tree={n_same}/{len(ident)} = "
          f"{n_same / max(1, len(ident)):.2f}  (scanned {db['trunk_commits_scanned']} trunk commits, "
          f"{len(db['non_merge_pushes'])} non-merge pushes)")
    for k, label in (("pr", "PR-head verify"), ("cand", "candidate verify"), ("trunk", "trunk verify")):
        rs = [r for r in db["runs"].values() if r.get("klass") == k]
        if not rs:
            continue
        n, m, lo, hi = med([j["sec"] for r in rs for j in r.get("jobs", []) if j["name"] == "verify"])
        print(f"\n{label}: runs={len(rs)} verify n={n} med={m:.2f}m min={lo:.2f}m max={hi:.2f}m")
        for s in HEAVY_STEPS:
            v = [step_sec(r, s) for r in rs]
            n2, m2, lo2, hi2 = med(v)
            if n2:
                print(f"  {s:34} n={n2:3} med={m2:.2f}m min={lo2:.2f}m max={hi2:.2f}m")
        ret = sum(1 for r in rs if (r.get("attempt") or 1) > 1)
        print(f"  flake retries={ret}/{len(rs)} = {ret / len(rs):.0%}")
        if k == "trunk":
            sk = sum(1 for r in rs if any(
                s["name"] == "Unit tests" and s.get("conclusion") == "skipped"
                for j in r.get("jobs", []) if j["name"] == "verify" for s in j.get("steps", [])))
            print(f"  proof-skip share (Unit tests skipped) = {sk}/{len(rs)}")

    if a.waste:
        runs = list(db["runs"].values())
        failed = sum(verify_sec(r) or 0 for r in runs
                     if (r.get("conclusion") or "") in ("failure", "cancelled", "timed_out"))
        retried = sum(verify_sec(r) or 0 for r in runs if (r.get("attempt") or 1) > 1)
        total = failed + retried
        n_landings = max(1, len(db["landings"]))
        print(f"\nwaste: failed_verify={failed/60:.1f}m retry_extra={retried/60:.1f}m "
              f"total={total/60:.1f}m over {len(runs)} runs = {total/60/n_landings:.2f}m per landing "
              f"(n_landings={len(db['landings'])})")
        print("  (a retry that also failed is counted in both terms, so this is an upper bound)")

    print(f"\nstore: {a.store}")


if __name__ == "__main__":
    main()
