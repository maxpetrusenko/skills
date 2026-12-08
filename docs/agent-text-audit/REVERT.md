# Revert guide

Base: `45f86ef` (origin/main), tag `pre-agent-text-audit-2026-12-07` (pushed). Branch: `chore/agent-text-audit`. Every recipe below was run in a throwaway `git worktree` at commit `84f5cd2` and the result compared with the tag (results under each recipe).

## Commits, oldest first

| # | commit | what |
|---|---|---|
| 1 | 63341a5 | inventory and open-rate docs (no skill change) |
| 2 | c2ef112 | delete 852 never-used and restating skills |
| 3 | ef28e12 | add check-skills.py and workflow; remove 26 broken-path skills |
| 4 | dcf9f83 | 5 framework skills reduced to pointers |
| 5 | d2d76b8 | delete humanizer, explainer-visuals, frontend-design (ablation) |
| 6 | 89d5439 | extra check-skills rules, name fixes, chmod, remove symlink |
| 7 | ad072cc, 5d092e7 | scorecard, rules-to-checks, eval files, first REVERT.md |
| 8 | dbbf004 | revert of commit 5 (restored the three skills pending the re-run) |
| 9 | 65826f4 | validators, required self-checks, tests, rules-to-checks rewrite |
| 10 | ea7ec33, e5edb26 | eval2 outcome (frontend-design deleted, explainer references removed) and its scorecard |
| 11 | 44f9df9, 44e769e, 5eb35f3, 251e716 | humanizer load-bug note; frontmatter and allowed-tools lint; smoke-load script and its two fixes |
| 12 | f688b59, 88cec4c, 6799097 | delete humanizer (eval3), eval3 docs, revert of that deletion |
| 13 | ba3fbdc | restore humanizer, frontend-design, billing-automation, changelog-automation |
| 14 | c1689fb, 82b25dd, 99dc254 | Gemini round 1: response and evidence; restore 148 executables, 26 dangling-path skills, 12 vendored-doc skills; gate proof |
| 15 | 84f5cd2 | Gemini round 2: restore explainer-visuals/references, 5 framework skills, artifacts-builder tarball and LICENSE; remove check-pointers; harden check-skills and both validators; smoke-load cleanup |
| 16 | later commits on the branch | docs only (this directory); nothing in them changes a skill |

## Revert everything (recommended)

One command reverts the whole branch and leaves the tree byte-identical to the tag (tested: 0 files differ from the tag):

```
git checkout -b revert-audit chore/agent-text-audit
git revert --no-edit --no-commit 45f86ef..chore/agent-text-audit
git commit -m "Revert agent-text audit"
```

The commits are not independent (the audit restored and re-deleted the same skills several times), so reverting them one at a time often conflicts. Tested single `git revert <sha>` at 84f5cd2: clean for 84f5cd2, ba3fbdc, f688b59, 251e716, 44f9df9, dcf9f83, c2ef112, 63341a5, 99dc254; conflicts for 82b25dd, 6799097, 5eb35f3, 44e769e, e5edb26, ea7ec33, 65826f4, dbbf004, 89d5439, d2d76b8, ef28e12, ad072cc, 5d092e7, 88cec4c, c1689fb. Use the whole-branch revert above, or the next recipe.

## Restore skill text without reverting history

`git checkout <tag> -- <path>` brings back files but never deletes files added after the tag, so the added files need an explicit `git rm`. Tested: after both steps, `git diff --cached <tag> -- skills scripts AGENTS.md CLAUDE.md .github tests` is empty.

```
git checkout pre-agent-text-audit-2026-12-07 -- skills scripts AGENTS.md CLAUDE.md
git rm -q -f .github/workflows/check-skills.yml tests/test_validators.py \
  scripts/check-skills.py scripts/smoke-load.py scripts/validate-frontend.py \
  skills/explainer-visuals/scripts/validate-explainer.py skills/plugin-authoring/scripts/validate-plugin.py \
  skills/artifacts-builder/RETAINED.md skills/connect-apps-plugin/RETAINED.md skills/elysiajs/RETAINED.md \
  skills/pi-planning-with-files/RETAINED.md skills/resend/RETAINED.md
```

(`git rm` of those files is needed only if you want the pre-audit tree exactly; keeping the checks is fine.)

## Restore one deleted skill

```
git checkout pre-agent-text-audit-2026-12-07 -- skills/<name>
```

Tested with `skills/nuxt`. Skills still deleted at the branch tip are listed in `still-deleted.txt` (834 directories: 832 Composio `*-automation` wrappers, `composio-skills`, `nuxt`). Four more (artifacts-builder, elysiajs, pi-planning-with-files, resend) lost their text but kept their code files under `RETAINED.md`; restore them with the same command. Evidence per group: `deletion-evidence.md`.
