#!/usr/bin/env python3
"""Regression test for the coverage gate, built on the stale-docs case (Max 2026-11-06).

Our v1 post https://x.com/petrusenko_max/status/2118690000661286945 summarised the paper
"Stale Instruction Files Override the Code in Coding Agents: A One-Sentence Fix" (arXiv:2610.30571)
but dropped many of its important points, so it must FAIL the 80% coverage gate. A fuller v2 that carries
them must PASS. Run: /opt/homebrew/bin/python3 test_scorecard_coverage.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scorecard

# The paper's important points (arXiv:2610.30571). important=True ones are what a sourced post must carry.
PAPER_POINTS = [
    ("40 small Python projects", True),
    ("two agents: Claude Code 2.1.302 / Sonnet 5.5 and Codex CLI 0.163.0 / GPT-6 Sol", True),
    ("16 kinds of coding convention", True),
    ("320 runs (40 x 2 agents x 2 conditions x 2 reps)", True),
    ("baseline 90.1% of choices followed the stale file (649 of 720)", True),
    ("Claude Code named the conflict in 79 of 80 runs, still followed in 86.2%", True),
    ("Codex rewrote working code in 20 of 80 runs; 17 broke the original tests", True),
    ("after the fix: 91.4% matched the code, no agent rewrote code, tests 89.4% -> 100%", True),
    ("cause: instruction files outrank tool output (code) by training, anti-prompt-injection", True),
    ("the one-sentence fix text itself", True),
    ("credit + link to the paper", True),
    ("limitations: Python only, single unattended runs", False),
    ("recommendation to user config / agent makers / model makers", False),
]


def card(carried_important: set, dims=scorecard.DIMS, floor=4):
    """A passing-on-the-8-dims card whose coverage block carries the named important points."""
    return {
        "scores": {d: floor for d in dims},
        "why": {d: "evidence" for d in dims},
        "visual_blocker": None,
        "source_supported": True,
        "private_detail": False,
        "coverage": {
            "source": {"kind": "paper", "url": "https://arxiv.org/abs/2610.30571",
                       "author": "liked post / arXiv:2610.30571"},
            "source_points": [
                {"point": p, "important": imp, "carried": (p in carried_important)}
                for p, imp in PAPER_POINTS
            ],
        },
    }


# v1: what we actually posted. Carried the problem framing, 40 projects, 79/80, 20-of-80/17, ~90%, cause, and the
# fix sentence; dropped model versions, 16 conventions, 320 runs, the 86.2% / after-fix proof, credit/link.
V1_CARRIED = {
    "40 small Python projects",
    "Claude Code named the conflict in 79 of 80 runs, still followed in 86.2%",   # had 79/80, not the 86.2%
    "Codex rewrote working code in 20 of 80 runs; 17 broke the original tests",
    "baseline 90.1% of choices followed the stale file (649 of 720)",            # had "roughly 90%", not exact
    "cause: instruction files outrank tool output (code) by training, anti-prompt-injection",
    "the one-sentence fix text itself",
}
# v2: carries every important point.
V2_CARRIED = {p for p, imp in PAPER_POINTS if imp}


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    return cond


def main() -> int:
    ok = True

    v1 = scorecard.verdict(card(V1_CARRIED))
    ok &= check(f"v1 coverage {v1['coverage_pct']}% < 80 -> card fails",
                v1["coverage_pct"] is not None and v1["coverage_pct"] < 80 and not v1["pass"])
    ok &= check("v1 reason names coverage",
                any("coverage" in r for r in v1["reasons"]))

    v2 = scorecard.verdict(card(V2_CARRIED))
    ok &= check(f"v2 coverage {v2['coverage_pct']}% >= 80 -> card passes",
                v2["coverage_pct"] == 100 and v2["pass"])

    # a non-sourced post (Max's own work) leaves coverage out: the gate stays silent.
    own = {"scores": {d: 4 for d in scorecard.DIMS}, "why": {d: "x" for d in scorecard.DIMS}}
    vo = scorecard.verdict(own)
    ok &= check("non-sourced post: coverage silent, passes",
                vo["coverage_pct"] is None and vo["sourced"] is False and vo["pass"])

    # sourced but points not extracted -> the gate refuses rather than waving it through.
    bad = {"scores": {d: 4 for d in scorecard.DIMS}, "why": {d: "x" for d in scorecard.DIMS}, "sourced": True}
    vb = scorecard.verdict(bad)
    ok &= check("sourced w/o source_points -> fails",
                not vb["pass"] and any("source_points" in r for r in vb["reasons"]))

    # explicit-count fallback works when points are not itemised.
    cnt = {"scores": {d: 4 for d in scorecard.DIMS}, "why": {d: "x" for d in scorecard.DIMS},
           "coverage": {"important_total": 10, "important_carried": 6}}
    vc = scorecard.verdict(cnt)
    ok &= check("count fallback 6/10 = 60% -> fails", vc["coverage_pct"] == 60 and not vc["pass"])

    print("\nall green" if ok else "\nFAILURES above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
