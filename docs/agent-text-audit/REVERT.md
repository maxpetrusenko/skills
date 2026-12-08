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
| 7 | ad072cc | scorecard, rules-to-checks, eval files, REVERT.md | `git revert ad072cc` |

Reverting commit 3 before commit 6 may conflict in scripts/check-skills.py; revert 6 first, then 3.

Restore all skill text to the pre-audit state in one step:

```
git checkout pre-agent-text-audit-2026-12-07 -- skills scripts
```

Restore one deleted skill:

```
git checkout pre-agent-text-audit-2026-12-07 -- skills/<name>
```

Deleted names are listed in `deleted-commit2.txt` and `deleted-commit3.txt` in this directory.
