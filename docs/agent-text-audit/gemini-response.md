# Response to the Gemini reviews: skills#5 (round 1: findings 11 and 15; round 2: see the end)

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

## Policy 4 (executable code in deleted skills): CONFIRMED, fixed

148 executable files (965,459 bytes) in 11 skills had been deleted. All 148 are restored byte for byte from the tag (checked: every path exists in the tree). Whole skills came back where their text came back (ai-elements, microsoft-foundry, reka-ui, document-skills, documentation-update). For skills whose text stays deleted, only the code was restored, each dir marked with `RETAINED.md`: elysiajs (14 files), resend (1), pi-planning-with-files (5), artifacts-builder (2). nestjs-best-practices got its 2 build scripts back. Byte-identical copies (pi-planning-with-files and artifacts-builder scripts have the same git blobs as the kept planning-with-files and web-artifacts-builder) are restored too and are dedupe candidates for Max to decide. Regression tests: `tests/test_validators.py::RetainedDirs` (a dir without SKILL.md fails unless it is a nested bundle or has RETAINED.md).

## Policy 3(c) dangling references: CONFIRMED, fixed

The 26 dangling-path skills deleted in commit 3 are restored; only the dead references were removed (103 lines: list items and "Reference: see X" lines; empty sections dropped), plus `skill-development`'s frontmatter name (`Skill Development` to `skill-development`) and `proactive-agent`'s step 5, which pointed to a missing script. `connect-apps-plugin` (README and commands, never a skill) is kept with RETAINED.md. The dangling-path check (`scripts/check-skills.py`, prose backticks and links outside code fences) fails on a missing path; tests: `tests/test_validators.py::DanglingPath` (fail on backtick path, fail on link, pass when the file exists, fenced example ignored).

## Policy 3 unmarked vendored docs: restored, candidates for Max to remove

These 12 skills are library or vendor documentation with no machine-checkable upstream marker, so the deletion could not be justified as verifiably RESTATES. All restored. If Max wants them gone, they are the removal candidates (bytes at the base tag, from `bytes.sh`: 4,651,354 together): ai-elements, cloudflare, mcp-apps-builder, microsoft-foundry, reka-ui, remotion-best-practices, sandbox-agent, shadcn-ui, tsdown, turborepo, vue-debug-guides, vueuse-functions.

## Pointer skills (commit 4): superseded, restored in round 2

Round 1 kept the cut and added `check-pointers.py`. Round 2 (below, finding 3) restored all five. `check-pointers.py` and its tests are removed.

## Still deleted (evidence holds)

832 Composio wrappers and the byte-identical `composio-skills` bundle, nuxt, resend and elysiajs (marked upstream; their code files are restored), artifacts-builder and pi-planning-with-files (duplicates; code restored). See `deletion-evidence.md`.

---

# Round 2: Gemini v2 re-review (REVIEW-v2.md), commit 84f5cd2

Each finding was reproduced first. Fix = regression test that fails on the old code and passes on the new; the fail-before output is `fail-before-proof.txt` (old check-skills.py, validators and smoke-load from 99dc254 run against the new tests).

| # | finding | verdict | action |
|---|---|---|---|
| 15 (open) | explainer-visuals/references deleted on one HTML-only task | CONFIRMED | restored (14 files, 933,389 bytes), `SKILL.md` references them again, marked inconclusive-kept in the scorecard. The eval2 comparison measured SKILL.md only; the references were never exercised, so it cannot justify deleting them |
| 1 | compound-docs `allowed-tools` with `#` comments | CONFIRMED (blocker) | `allowed-tools: Read, Write, Bash, Grep`; check-skills now fails on `#` inside `allowed-tools` (`CheckSkillsReview::test_hash_comment_in_allowed_tools_fails`, fails on the old script) |
| 2 | artifacts-builder tarball deleted; orphan frontend-design LICENSE | CONFIRMED (blocker) | `shadcn-components.tar.gz` (19,967 bytes) restored; `docs/.../retired/frontend-design-LICENSE.txt` removed. The LICENSE of artifacts-builder is back where it was (the rename in the diff was the same blob) |
| 3 | framework pointers; explainer references | CONFIRMED (blocker) | all 5 framework skills restored in full (7,408,486 bytes), listed as owner-decision removal candidates. `check-pointers.py` checked only that npm names exist, not that the consumer enforces the rules, so it could not support Policy 3b; removed with its tests and its CI step |
| 7 | prose edits to dodge the path regex | CONFIRMED (major) | `skill-development` and `plugin-authoring` restored to their original text (their example paths are hypothetical); a `<!-- check-skills: example-paths -->` marker, honoured only when present in the file, skips the dangling-path rule for those files and for `explainer-visuals`; the rule itself is unchanged for every other file. Empty headings (`### Reference Files`, `## Scripts` and similar) removed in the restored skills that had them. Tests: `CheckSkillsReview::test_example_marker_skips_path_rule`, `DanglingPath` |
| 8 | check-skills.py determinism and gaps | CONFIRMED (major) | near-duplicate sketch uses blake2b (same result under every `PYTHONHASHSEED`; test runs 3 seeds); frontmatter regex handles CRLF and requires the closing `---` at line end; fences parsed line by line (4-backtick fences containing 3-backtick blocks); nested `SKILL.md` frontmatter is checked; symlink and credential-file checks now run in RETAINED and nested dirs. Tests `CheckSkillsReview::*` (5 fail on the old script) |
| 9 | validators bypassed or crashing | CONFIRMED (major) | both validators now resolve `:root` custom properties (`--bg`, `--font-body`), read colours only from `<style>` blocks and `style=""` attributes, accept only 3 or 6 hex digits, and detect plain white via `rgb()` or `var()`. Dark pages via variables, system fonts via `--font-body`, `rgb(255,255,255)` and `href="#bad"` or prose hex are covered by `ValidatorsReview` (4 fail on the old scripts) |
| 10 | REVERT.md and stale docs | CONFIRMED (major) | `REVERT.md` regenerated: chronological SHAs through 84f5cd2, whole-branch revert and tag-restore recipes with explicit `git rm` of added files, every recipe tested in a throwaway worktree (see the file); `deleted-commit2.txt` and `deleted-commit3.txt` replaced by the generated `still-deleted.txt`; `inventory.md:27` placeholders filled; `rules-to-checks.md` rewritten for the restores (counts 35 rules, 5 NOT-CHECKABLE = 14%); `gate-mini.txt` cites the real HEAD |
| 28 | temp dir leaks | CONFIRMED (minor) | `smoke-load.py` removes its temp dir in `finally` (`SmokeParsing::test_smoke_load_removes_its_tmpdir_even_on_error` fails on the old script); test helpers clean their dirs and the suite runs clean under `-W error::ResourceWarning` |

Gate on the mini at 84f5cd2: `check-skills.py` 0 problems; 45 tests OK with `-W error::ResourceWarning`. Bytes (bytes.sh, mini): whole tree 52,262,047 at the tag, 46,360,774 at HEAD (5,901,273 removed, 11.3 percent), 525 skill directories at HEAD versus 1359 at the tag. The deletions that remain are the 832 Composio wrappers, the identical `composio-skills` bundle, nuxt, resend and elysiajs text, and artifacts-builder and pi-planning-with-files duplicates, each with evidence in `deletion-evidence.md`.

## Removal candidates for Max (owner decision, none deleted)

The 12 vendored-doc skills listed above plus the 5 framework skills (react-native-best-practices 6,616,960 bytes, nestjs-best-practices 353,997, vercel-react-best-practices 171,914, vercel-react-native-skills 155,046, vue-best-practices 110,569).
