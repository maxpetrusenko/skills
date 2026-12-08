# Response to the Gemini review: skills#5 (findings 11 and 15, skills parts)

Policy: `~/.agent-fleet/audits/gemini-fix-policy.md`. Review: `REVIEW.md` findings 11 and 15, detail in `out-A.md`.

## Finding 11 (truncated packet): CONFIRMED, fixed by regenerating the packet

The packet had an empty `## DIFF` and a file list cut after 12 deleted skills. Regenerated untruncated at `~/agent-text-audit-review/v2/skills5-*.md` in parts of at most 300 KB: the full file list, the full diff of every non-deletion change, and a per-directory summary with bytes for deletions (deletions are not diffed line by line; `git diff --stat` and the list are in the packet). Other claims in the finding:
- "Condition C reused across altered prompts and `--allowedTools`": CONFIRMED as a deviation, disclosed in the scorecard. Reuse is valid only if the changes are inert for C: the added prompt sentence names a skill that C does not have, and `Skill` in the allow-list has no effect without a skill (every C init event lists only built-in skills). The first-run table is superseded by the forced-load runs.
- "852 skills deleted purely from 60-day zero-open counts": CONFIRMED and corrected. The deletion rests on evidence class per group, not on zero opens: see `deletion-evidence.md`. Two skills (`billing-automation`, `changelog-automation`) matched the `*-automation` name pattern but are standalone guides; restored.
- "frontend-design deleted despite +1.32 over C": CONFIRMED. Restored (inconclusive, kept).

## Finding 15 (ceiling, same-family judge, n=3): CONFIRMED for judge family and power, partly for ceiling

Per skill, using the policy ceiling rule (ceiling-bound = all medians >= 9.5 or probes 100% in every run) and the review's headroom concern:

| skill | run | A | B | C | headroom over C | discriminates? | probes / judge | outcome |
|---|---|---|---|---|---|---|---|---|
| explainer-visuals | eval2 | 8.22 | 9.08 | 4.83 | 10.0 - 4.83 = 5.17 | yes | probes 10-13/13 per run (one 13/13), judge 7-9 | kept: B over C by 4.25 (valid) |
| frontend-design | eval2 | 9.14 | 9.14 | 7.82 | 10.0 - 7.82 = 2.18 | weakly: B needs 9.82 of 10; A and B reached 9.14, C spread 7.82-8.22 overlaps B 8.28-9.6 | probes 11-13/13, judge 8-9 | inconclusive, kept (was deleted; restored) |
| humanizer | eval3 | 8.0 | 8.4 | 8.8 | 10.0 - 8.8 = 1.2 | no: keep rule needs B >= 10.8, unreachable | probes 11-14/15, judge 7-9 | inconclusive, kept (was deleted; restored) |

- None of the three is ceiling-bound by the policy rule (no condition median >= 9.5, probes below 100% in most runs). The review's wider criterion (C > 8.0) does hold for humanizer (8.8), and there the +2 keep rule is arithmetically unreachable, so humanizer is inconclusive regardless.
- Judge family: Claude Haiku for every run of all three skills, the same family as the Sonnet worker. `codex exec` fails on the mini (codex 0.132 cannot decode the model list). Scores are therefore not independent of the worker family. Probe pass rates are deterministic and family-independent; the judge accounts for 40% of the score. Not fixed here: needs a working cross-family judge.
- Power: n=3 per cell, so one run moves a median by up to a full step; margins under about 1 point are noise. explainer-visuals (+4.25) is the only difference larger than the observed run-to-run spread (C 4.77-6.15, B 8.22-9.6).
- Global instruction and history leaks: ablation runs used `--setting-sources project,local` and the init events list only built-in skills in C, so user-scope skills did not load. No run issued `git show`, `git log` or `git checkout` against the audit tag or the repo clone (checked in eval2 and eval3 jsonl). Global `~/.claude/CLAUDE.md` is excluded by `--setting-sources`; I did not verify that no other global memory file loaded.

## Policy 4 (executable code in deleted skills): REPORT

148 executable files (965,459 bytes) were deleted inside 11 skills. Not restored here; the owner decides. Detail in `deleted-executables.md`.
