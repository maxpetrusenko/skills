# Pointer index — multi-wave orchestration learnings (2026-08-17)

This file exists so future sessions find the two detailed references for the
TantraStudio 7-lane conversion overhaul. Read them before running another
multi-lane site wave.

- `references/conversion-lane-waves-2026-08-17.md` — the Max-mandated
  SEQUENTIAL implement→review wave protocol (audit agents → one lane plan per
  file → per-wave read-only review agent before the next wave → final report
  carries "Review ready"), plus the DeepSeek reasoning max_tokens bug, the
  chat statelessness fix, deploy-version probing when Coolify CLI is flaky,
  and analytics corrections (CF WA has no custom events; PostHog owns the
  product funnel).
- `references/review-agent-false-positives-2026-08-17.md` — review BLOCKED
  verdicts are a claim list, not a verdict. Blocker-by-blocker table of 7
  claimed blockers across two waves where only 1 was real. The durable
  protocol: independently verify each blocker (clean env, git status on exact
  files, grep the file, runtime with the tool that works in YOUR env).

Summary for quick recall:
1. Never run parallel implementation agents on the same static repo — git
   races + CI collisions. Waves are sequential by design.
2. A per-wave review agent is mandatory, but its BLOCKED is input, not truth.
   Re-check every blocker with direct evidence; ~85% were false positives
   (env-polluted test run, stale browser cache, worker egress-IP 403,
   CTA-link-label `text` misread as chat text). One real catch: JSON-LD
   trailing comma (0749d5f).
3. Final consolidated report to Max ends with "Review ready".
