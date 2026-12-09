# Scorecard (phase 2 ablation)

Pre-registered protocol: `~/.agent-fleet/audits/agent-text-audit-protocol.md`. 3 skills x conditions A (full original skill from tag `pre-agent-text-audit-2026-12-07`), B (post-prune domain-only = SKILL.md only), C (no skill) x 3 reps = 27 runs, `claude -p --model sonnet`, 2 concurrent, `--permission-mode acceptEdits`, `--setting-sources project,local`. Score per run = probe pass rate x 6 + judge x 0.4 (judge: Claude Haiku, blinded to condition, sees stripped diff plus rubric; `codex exec` is broken on the mini, codex 0.132 fails to decode the model list, so Haiku was used for every run). Task prompts, probes, rubrics, fixtures and the sealed key are in `docs/agent-text-audit/eval/`.

Tasks: humanizer = rewrite a press-release draft (15 probes); explainer-visuals = one phone-sized before/after HTML explainer (13 probes); frontend-design = single-file ceramics-studio landing page (13 probes). The third skill was frontend-design instead of bizops (bizops needs live infra).

## Medians and prune rule

| skill | A median | B median | C median | A vs B (keep A only if A >= B+2) | winner vs C (keep only if >= C+2) | outcome |
|---|---|---|---|---|---|---|
| humanizer | 8.4 | 8.8 | 8.8 | B (diff -0.40) | C (diff +0.00) | delete skill text |
| explainer-visuals | 6.55 | 5.23 | 4.83 | B (diff +1.32) | C (diff +0.40) | delete skill text |
| frontend-design | 8.74 | 8.28 | 7.82 | B (diff +0.46) | C (diff +0.46) | delete skill text |

The rule was applied mechanically: all three skills lose, so the skill dirs are deleted (commit `d2d76b8`). README (humanizer) and LICENSE (frontend-design) are human-facing and out of scope per the scope guard, so they were moved to `docs/agent-text-audit/retired/`, not deleted.

No pair reached the +2 threshold. The closest were explainer-visuals A vs C (+1.72) and frontend-design A vs C (+0.92). With n=3 per cell and a 2-point margin the rule cannot detect a smaller real benefit; it will delete skills that help a little.

## Per-run scores

Blinded (by id), then unblinded.

| id | task | cond | probe pass rate | judge | score | turns | skill invoked | valid |
|---|---|---|---|---|---|---|---|---|
| r07d8 | explainer-visuals | C | 0.462 | 4 | 4.37 | 2 | False | True |
| r0b77 | humanizer | A | 1.0 | 8 | 9.2 | 5 | True | True |
| r0bad | explainer-visuals | B | 0.462 | 4 | 4.37 | 2 | False | True |
| r0fc2 | humanizer | B | 0.933 | 8 | 8.8 | 4 | False | True |
| r0ffc | humanizer | C | 0.933 | 8 | 8.8 | 3 | False | True |
| r1c82 | frontend-design | C | 0.769 | 8 | 7.82 | 2 | False | True |
| r25dd | explainer-visuals | A | 0.846 | 9 | 8.68 | 4 | True | True |
| r3dd6 | explainer-visuals | B | 0.538 | 5 | 5.23 | 2 | False | True |
| r45d5 | humanizer | A | 0.8 | 9 | 8.4 | 6 | True | True |
| r4cc9 | humanizer | A | 0.733 | 9 | 8.0 | 4 | False | True |
| r4f9a | humanizer | B | 0.933 | 8 | 8.8 | 4 | False | True |
| r5975 | explainer-visuals | C | 0.692 | 3 | 5.35 | 2 | False | True |
| r5b3b | frontend-design | B | 0.846 | 8 | 8.28 | 2 | False | True |
| r65bb | frontend-design | C | 0.769 | 9 | 8.22 | 2 | False | True |
| r7ed1 | explainer-visuals | B | 0.538 | 6 | 5.63 | 2 | False | True |
| r88fb | humanizer | B | 0.8 | 9 | 8.4 | 4 | True | True |
| r89a4 | humanizer | C | 0.8 | 8 | 8.0 | 3 | False | True |
| r9199 | explainer-visuals | C | 0.538 | 4 | 4.83 | 2 | False | True |
| r94fb | frontend-design | A | 0.769 | 9 | 8.22 | 2 | False | True |
| r9c78 | humanizer | C | 0.933 | 8 | 8.8 | 4 | False | True |
| rb99a | frontend-design | C | 0.769 | 8 | 7.82 | 2 | False | True |
| rbc8d | frontend-design | B | 0.769 | 8 | 7.82 | 2 | False | True |
| rc00c | explainer-visuals | A | 0.692 | 6 | 6.55 | 2 | False | True |
| rc0ac | frontend-design | B | 1.0 | 9 | 9.6 | 4 | True | True |
| rdbae | frontend-design | A | 0.923 | 8 | 8.74 | 2 | False | True |
| rdf98 | explainer-visuals | A | 0.615 | 6 | 6.09 | 2 | False | True |
| re2b0 | frontend-design | A | 0.923 | 9 | 9.14 | 2 | False | True |

## Leak and isolation audit

- Isolation: the init event of every run was checked. Condition C runs listed 14 skills, all built-in (no `explainer-visuals`, `humanizer`, `frontend-design`, nor any user-scope skill). A and B runs listed 15 skills, the extra one being the skill under test. All 27 runs valid. No user-scope copy loaded in C.
- History leaks: no run issued `git show`, `git log`, `git checkout`, referenced the audit tag, read `~/.claude`, or read the audit repo clone. The only `.claude/skills` read was one project-scope read of `humanizer/SKILL.md` in condition A.
- Skill actually opened: in the 18 A and B runs, the skill was invoked via the Skill tool in 4 (humanizer 3 of 6, explainer-visuals 1 of 6, frontend-design 1 of 6). In 14 runs the skill was present but never loaded, so A and B were mostly the same as C. That is the main reason medians barely differ, and a limit of this design: the task prompts did not name the skill.
- Never opened across all 27 runs: 16 files (humanizer/README.md, frontend-design/LICENSE.txt, and the 14 non-SKILL.md files of explainer-visuals: references and images). SKILL.md of each skill was opened (via Skill tool) in at least one run.

Skill-invoked runs scored: explainer-visuals A 8.68 (best of its 9 runs), frontend-design B 9.6 (best of its 9), humanizer A 8.4 and 9.2, humanizer B 8.4. Unloaded runs of the same skills median lower for explainer and frontend. Invoking helped on average but n is 1 per cell.

## Probes that failed in every run: wrong probe or real failure?

- explainer-visuals `eyebrow_format` (0 of 9): PROBE WRONG. It required uppercase `PROJECT / KIND`; models wrote `Queue Refactor / Performance` and the skill's uppercase comes from CSS. Re-scored with a case-insensitive pattern (`probes/explainer-visuals.alt.py` on mini, not used for the pre-registered score): medians A 6.55, B 5.23, C 4.83, identical to the registered ones, so the outcome does not change.
- explainer-visuals `light_theme` (1 of 9), `named_typeface` (2 of 9): real failures. Outputs used dark backgrounds (#0f1117) and system font stacks, including two A runs.
- frontend-design `two_distinct_families` (2 of 9) and `staggered_delay` (2 of 9): real failures, checked by reading outputs (Georgia plus system-ui or Arial; no `animation-delay`).
- All other probes passed in all 9 runs (humanizer fact preservation, form markup, etc.), so they do not discriminate between conditions. Humanizer probes saturate: every condition scores 8 to 9.

## Bytes (from `~/agent-text-audit/bytes.sh`, base tag vs branch HEAD 89d5439)

```
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills                                                         52214133   30278853
AGENTS.md                                                         15992      15992
CLAUDE.md                                                         10924      10924
scripts                                                           20998      25469
.github                                                               0        285
TOTAL                                                          52262047   30331523
---
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills/humanizer                                                  22797          0
skills/explainer-visuals                                         939645          0
skills/frontend-design                                            14306          0
skills/nestjs-best-practices                                     353997       1116
skills/vercel-react-best-practices                               171914        952
skills/react-native-best-practices                              6616960       1021
skills/vercel-react-native-skills                                155046        710
skills/vue-best-practices                                        110569        860
skills/composio-skills                                          2742874          0
TOTAL                                                          11128108       4659
```

The `skills` total includes images and scripts, not only agent text. Commits 2 to 4 and 6 of this branch: see REVERT.md.

## Recurring failure modes in runs and where they went

Dark theme and system fonts in explainer outputs, and shorthand-only animations in landing pages, recur. They are covered by probes in `eval/probes/`, not prose. No new check was added to the repo for them because the skills that described them are deleted and the repo ships no UI output to lint.

# eval2: forced-load re-run

Why: in the first run the skill loaded in only 4 of 18 A/B runs, so A/B vs C did not measure the skill. In eval2 every A and B task prompt ends with `Use the <name> skill.` The C runs are reused from the first run: C has no skill installed, so the added sentence would do nothing there (the init event of every C run lists no such skill). 18 new runs (3 skills x A,B x 3 reps); same conditions, probes, rubrics and +2 median rule as pre-registered. Prompts, key, per-run raw results and re-judge output are in `docs/agent-text-audit/eval2/`.

Judge: Claude Haiku, blinded, re-run on every eval2 run and on the 9 reused C runs, scoring only the last line of the reply (markdown bold stripped, e.g. `**9**`). This replaces the first-digit parse used in the first run, so the C medians below differ slightly from the first table. Score = probes pass rate x 6 + judge x 0.4.

Load rate: a run counts as loaded when the init event lists the skill AND the Skill tool call returned without error AND the skill body was injected into the conversation (an `Unknown skill` or error result counts as not loaded). History reads (`git show`, `git log`, `git checkout`, the audit tag, the audit repo clone): none in any eval2 run; none excluded.

## Per-run (unblinded)

| id | skill | cond | probes | judge (last line) | score | skill loaded |
|---|---|---|---|---|---|---|
| q6771 | explainer-visuals | A | 10/13 | 9 | 8.22 | yes |
| q7f66 | explainer-visuals | A | 11/13 | 7 | 7.88 | yes |
| qf8a1 | explainer-visuals | A | 11/13 | 9 | 8.68 | yes |
| q5f5d | explainer-visuals | B | 13/13 | 9 | 9.6 | yes |
| q2ee3 | explainer-visuals | B | 10/13 | 9 | 8.22 | yes |
| q151d | explainer-visuals | B | 11/13 | 10 | 9.08 | yes |
| r5975 | explainer-visuals | C | 9/13 | 5 | 6.15 | n/a (C, reused) |
| r9199 | explainer-visuals | C | 7/13 | 4 | 4.83 | n/a (C, reused) |
| r07d8 | explainer-visuals | C | 6/13 | 5 | 4.77 | n/a (C, reused) |
| q22f2 | frontend-design | A | 11/13 | 9 | 8.68 | yes |
| qb176 | frontend-design | A | 13/13 | 9 | 9.6 | yes |
| qdbc7 | frontend-design | A | 12/13 | 9 | 9.14 | yes |
| q1972 | frontend-design | B | 13/13 | 9 | 9.6 | yes |
| q8532 | frontend-design | B | 11/13 | 8 | 8.28 | yes |
| q486b | frontend-design | B | 12/13 | 9 | 9.14 | yes |
| r65bb | frontend-design | C | 10/13 | 9 | 8.22 | n/a (C, reused) |
| r1c82 | frontend-design | C | 10/13 | 8 | 7.82 | n/a (C, reused) |
| rb99a | frontend-design | C | 10/13 | 8 | 7.82 | n/a (C, reused) |
| qf7e1 | humanizer | A | 13/15 | 8 | 8.4 | no (Skill tool error) |
| qbdae | humanizer | A | 12/15 | 8 | 8.0 | no (Skill tool error) |
| q96b5 | humanizer | A | 12/15 | 8 | 8.0 | no (Skill tool error) |
| q5842 | humanizer | B | 13/15 | 8 | 8.4 | no (Skill tool error) |
| q682a | humanizer | B | 14/15 | 8 | 8.8 | no (Skill tool error) |
| qa01e | humanizer | B | 13/15 | 9 | 8.8 | no (Skill tool error) |
| r9c78 | humanizer | C | 14/15 | 8 | 8.8 | n/a (C, reused) |
| r0ffc | humanizer | C | 14/15 | 9 | 9.2 | n/a (C, reused) |
| r89a4 | humanizer | C | 12/15 | 8 | 8.0 | n/a (C, reused) |

## Medians and rule

| skill | load rate in A | A | B | C | A vs B | B vs C | outcome |
|---|---|---|---|---|---|---|---|
| humanizer | 0/3 | 8.00 | 8.80 | 8.80 | B (-0.80) | C (+0.00) | untested, kept (load rate in A 0/3) |
| explainer-visuals | 3/3 | 8.22 | 9.08 | 4.83 | B (-0.86) | keep (+4.25) | keep B (SKILL.md only); references/ deleted (never opened); references restored after review, see the end |
| frontend-design | 3/3 | 9.14 | 9.14 | 7.82 | B (+0.00) | C (+1.32) | delete skill text |

Load detail: humanizer: 0/3 (Skill tool returned is_error for all 6 A/B runs: "Execute skill: humanizer"; the body was never injected); explainer-visuals: 3/3 (body injected in all 6 A/B runs); frontend-design: 3/3 (body injected in all 6 A/B runs).

Outcomes applied on the branch (commit `ea7ec33`):
- explainer-visuals: B beats C by 4.25 (A 8.22, B 9.08, C 4.83). Keep the SKILL.md-only version; `references/` (14 files, opened in 0 runs) removed and the four reference bullets dropped from SKILL.md. The validator and required self-check stay.
- frontend-design: A 9.14, B 9.14, C 7.82; B beats C by 1.32, under the +2 margin. Skill deleted; `validate-frontend.py` moved to `scripts/` (used by the ui-ux-pro-max rule rows); LICENSE moved to `docs/agent-text-audit/retired/`.
- humanizer: untested, kept. Defect found: the Skill tool returns an error for humanizer in this repo's version (cause not verified; its frontmatter has `version` and an `allowed-tools` list that other skills lack), so a forced `Use the humanizer skill` cannot load it. Fix the frontmatter and re-test; not done here.

Caveats: n=3 per cell; Haiku judge; the explainer A-vs-B difference (B +0.86) is within noise; the first-run table above used the unforced prompt and a first-digit judge parse, and is superseded by this section for the keep or delete decision.

## Bytes after eval2 (from `~/agent-text-audit/bytes.sh`, base tag vs branch HEAD ea7ec33)

```
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills                                                         52214133   30313486
scripts                                                           20998      28780
.github                                                               0        336
tests                                                                 0       5577
AGENTS.md                                                         15992      15992
CLAUDE.md                                                         10924      10924
TOTAL                                                          52262047   30375095
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills/humanizer                                                  22797      22797
skills/explainer-visuals                                         939645       9858
skills/frontend-design                                            14306          0
TOTAL                                                            976748      32655
     480
```

# eval3: humanizer re-run with the Skill tool allowed

Cause of the eval2 failure and the fix: `humanizer-load-bug.md`. eval3 adds `Skill` to the allow-list (A and B; C reused from the first run, where no skill was installed, so the allow-list change is inert). Same conditions, bases, probes, rubric and +2 rule. Prompt ends with `Use the humanizer skill.` Judge: Claude Haiku, last line only (bold stripped), retried once on a parse miss.

Load rate: a run counts as loaded only when the Skill tool_result is not an error AND the skill body was injected. Result: **A 3/3, B 3/3**, no `is_error`. History reads (`git show`, `git log`, `git checkout`, the audit tag, the repo clone): none in the 6 runs; none excluded.

| id | cond | probes | judge (last line) | score | loaded |
|---|---|---|---|---|---|
| s0e38 | A | 13/15 | 7 | 8.0 | yes |
| s5176 | A | 12/15 | 8 | 8.0 | yes |
| se288 | A | 13/15 | 8 | 8.4 | yes |
| s1caf | B | 13/15 | 8 | 8.4 | yes |
| sb6f4 | B | 11/15 | 7 | 7.2 | yes |
| sd7db | B | 13/15 | 8 | 8.4 | yes |
| r9c78 | C | 14/15 | 8 | 8.8 | n/a (C reused) |
| r0ffc | C | 14/15 | 9 | 9.2 | n/a (C reused) |
| r89a4 | C | 12/15 | 8 | 8.0 | n/a (C reused) |

Medians: A 8.0, B 8.4, C 8.8. A vs B: B (A is not >= B+2). B vs C: 8.4 < 8.8+2, so C wins. Outcome: **delete skill text** (commit `f688b59`); `README.md` moved to `docs/agent-text-audit/retired/`.

Smoke test (`scripts/smoke-load.py`, run on the mini, not CI): the driver's first smoke run printed `478/480 skills listed` and `humanizer: not-called`. Two findings, both fixed in the script: the two unlisted skills (`m15-anti-pattern`, `next-best-practices`) are `user-invocable: false`, which the init event omits by design, so they are now excluded and reported; and the prompt was swallowed by the variadic `--allowedTools`, so no skill was called. After the fix: `478/478 skills listed (2 excluded)`, `humanizer: loaded`, `explainer-visuals: loaded` (`eval3/smoke-after-fix.txt`).

# Final decision table (all three skills)

| skill | forced-load run | load in A | A | B | C | outcome |
|---|---|---|---|---|---|---|
| explainer-visuals | eval2 | 3/3 | 8.22 | 9.08 | 4.83 | keep SKILL.md only; references/ removed; validator and self-check kept |
| frontend-design | eval2 | 3/3 | 9.14 | 9.14 | 7.82 | deleted (B over C 1.32); validator kept in `scripts/` |
| humanizer | eval3 | 3/3 | 8.0 | 8.4 | 8.8 | deleted (B under C) |

Caveats: n=3 per cell, Haiku judge, A and B near-identical text for humanizer and frontend-design; the +2 margin cannot detect small benefits, so humanizer and frontend-design lose on a margin rather than a measured harm.

## Bytes after eval3 (from `~/agent-text-audit/bytes.sh`, base tag vs branch HEAD f688b59)

```
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills                                                         52214133   30290512
scripts                                                           20998      33296
.github                                                               0        336
tests                                                                 0       7591
AGENTS.md                                                         15992      15992
CLAUDE.md                                                         10924      10924
TOTAL                                                          52262047   30358651
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills/humanizer                                                  22797          0
skills/explainer-visuals                                         939645       9858
skills/frontend-design                                            14306          0
TOTAL                                                            976748       9858
     479
```

# After the Gemini review (2026-12-08)

Policy `gemini-fix-policy.md`, response `gemini-response.md`. Changes to the earlier decisions:

| skill | outcome before | outcome now | why |
|---|---|---|---|
| explainer-visuals | kept as SKILL.md only, references/ removed | unchanged | B over C by 4.25; the only valid, discriminating comparison |
| frontend-design | deleted | restored, inconclusive, kept | +1.32 over C is positive, n=3, same-family judge; the deletion rested on a margin, not on harm |
| humanizer | deleted | restored, inconclusive, kept | rule needs B >= C+2 = 10.8, unreachable |
| billing-automation, changelog-automation | deleted by name pattern | restored | standalone guides, not Composio wrappers |

Judge family: Claude Haiku for every run (same family as the Sonnet worker). Per-skill discrimination table: `gemini-response.md`. Evidence class for the remaining deletions: `deletion-evidence.md`. Executable files inside deleted skills (policy 4): `deleted-executables.md`.

# Policy follow-up (2026-12-08, commit 82b25dd)

Restored: all 148 executable files, the 26 dangling-path skills (dead references removed, not the skills), the 12 vendored-doc skills with no machine-checkable marker. Added: dangling-path tests, RETAINED.md rule, `scripts/check-pointers.py` for the 5 pointer skills. Deletions that remain: 832 Composio wrappers, the identical bundle, nuxt, resend, elysiajs, artifacts-builder, pi-planning-with-files (code files of the last four kept). Evidence per group: `deletion-evidence.md`; response: `gemini-response.md`. The decision table above is unchanged for the three ablated skills except that humanizer and frontend-design are kept (inconclusive).

# Gemini v2 re-review (2026-12-08, commit 84f5cd2)

Details in `gemini-response.md`, round 2. Decision changes: explainer-visuals/references restored (inconclusive, kept: the ablation never used them); the 5 framework skills (commit 4 pointers) restored in full as owner-decision removal candidates; artifacts-builder tarball restored. Whole tree: 52,262,047 bytes at the tag, 46,360,774 at HEAD (bytes.sh on the mini). Remaining deletions: 834 skill directories (`still-deleted.txt`), evidence in `deletion-evidence.md`.
