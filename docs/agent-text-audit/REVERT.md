# Revert guide

Base: `45f86ef` (origin/main), tag `pre-agent-text-audit-2026-12-07` (pushed). Branch: `chore/agent-text-audit`.

| # | commit | what | revert alone |
|---|---|---|---|
| 1 | 63341a5 | inventory and open-rate docs (no skill change) | `git revert 63341a5` |
| 2 | c2ef112 | delete 852 never-used and restating skills | `git revert c2ef112` |
| 3 | ef28e12 | add check-skills.py and workflow; remove 26 broken-path skills | `git revert ef28e12` |
| 4 | dcf9f83 | 5 lint-able skills reduced to pointers | `git revert dcf9f83` |
| 5 | d2d76b8 | delete humanizer, explainer-visuals, frontend-design (ablation) | `git revert d2d76b8` |
| 6 | 89d5439 | extra check-skills rules, name fixes, chmod, remove symlink | `git revert 89d5439` |
| 5r | dbbf004 | revert of commit 5 (restored the three skills pending the re-run) | `git revert dbbf004` |
| 8 | 65826f4 | validators, required self-checks, tests, rules-to-checks rewrite | `git revert 65826f4` |
| 9 | ea7ec33 | eval2 outcome: delete frontend-design, trim explainer-visuals references | `git revert ea7ec33` |
| 10 | 44f9df9, 44e769e | humanizer load-bug note; frontmatter lint, 11 allowed-tools fixes, smoke-load script | `git revert 44e769e 44f9df9` |
| 11 | f688b59 | delete humanizer (eval3) | `git revert f688b59` |
| 12 | 6799097, ba3fbdc | Gemini follow-up: revert of the humanizer deletion, restore frontend-design, billing-automation, changelog-automation | `git revert ba3fbdc 6799097` |
| 13 | 82b25dd | restore 148 executables, 26 dangling-path skills, 12 unmarked vendored docs; add dangling-path and pointer checks | `git revert 82b25dd` |
| 7 | ad072cc | scorecard, rules-to-checks, eval files, REVERT.md | `git revert ad072cc` |

Commit 5 (d2d76b8) was reverted by dbbf004, so the humanizer, explainer-visuals and frontend-design deletion is now only the part in ea7ec33 (frontend-design deleted, explainer-visuals references removed).

Later fixes to scripts/smoke-load.py sit between 44e769e and f688b59; revert them with the commit they fix.

After 82b25dd the only skills still deleted are the 832 Composio wrappers, the composio-skills bundle, nuxt, resend, elysiajs (code kept), artifacts-builder and pi-planning-with-files (code kept).

Reverting commit 3 before commit 6 may conflict in scripts/check-skills.py; revert 6 first, then 3.

Restore all skill text to the pre-audit state in one step:

```
git checkout pre-agent-text-audit-2026-12-07 -- skills scripts
# tests/ and the validators are new files; restoring skills/scripts to the tag removes check-skills too
```

Restore one deleted skill:

```
git checkout pre-agent-text-audit-2026-12-07 -- skills/<name>
```

Deleted names are listed in `deleted-commit2.txt` and `deleted-commit3.txt` in this directory.
