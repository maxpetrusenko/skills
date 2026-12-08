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
