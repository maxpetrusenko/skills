# Evidence class per deleted group (policy 3), after the restores

Byte figures come from `~/agent-text-audit/bytes.sh` run on the mini (tag vs branch HEAD 84f5cd2). The full list of directories still deleted is `still-deleted.txt`.

## Still deleted

| group | skills | bytes at base | bytes at HEAD | evidence class | evidence |
|---|---|---|---|---|---|
| G1 `composio-skills` bundle | 1 dir (832 SKILL.md + marketplace.json) | 2,742,874 | 0 | DUPLICATE, verified | all 832 SKILL.md share a git blob with the top-level twin of the same name; the twins are G2 |
| G2 `*-automation` Composio wrappers | 832 | 2,713,101 | 0 | WRAPPER, verified | 832 of 832 SKILL.md name composio; 770 call `RUBE_SEARCH_TOOLS` (tool schemas come from the toolkit at runtime); each dir holds SKILL.md only |
| G3 vendored with upstream marker | 3: nuxt, resend, elysiajs | 462,387 | 15,825 (code restored) | VENDORED-MARKED | nuxt `source: Generated from https://github.com/nuxt/nuxt`; resend `source: https://github.com/resend/resend-skills`; elysiajs says to consult elysiajs.com/llms.txt for examples and API |
| G5 near-duplicate losers | 2: artifacts-builder, pi-planning-with-files | 94,424 | 61,331 (code, tarball and LICENSE restored) | DUPLICATE | artifacts-builder vs web-artifacts-builder Jaccard 0.997, script blobs identical; pi-planning-with-files vs planning-with-files 0.87, script blobs identical |
| G7 machine-local symlink | 1: everything-claude-code (mode 120000, 64 bytes) | 64 | 0 | DEAD-REFERENCE, verified | the blob is the path `/Users/maxpetrusenko/Desktop/Projects/oss/everything-claude-code`, outside the repo; removed in 89d5439 and now rejected by the symlink rule in `check-skills.py` (`CheckSkills` symlink tests) |

## Restored after the policy review

| group | what | action |
|---|---|---|
| executables | 148 files, 11 skills, 965,459 bytes | all restored (policy 4) |
| G6 dangling-path skills | 26 skills, 2,858,040 bytes | restored; 103 dead-reference lines removed (plus 8 empty headings); check and tests added (policy 3c) |
| G4 unmarked vendored docs | 12 skills, 4,651,354 bytes | restored; listed in `gemini-response.md` as removal candidates for Max |
| false `*-automation` matches | billing-automation, changelog-automation | restored (standalone guides) |
| frontend-design, humanizer | 2 skills | restored (inconclusive, kept) |
| explainer-visuals/references | 14 files, 933,389 bytes | restored (round 2, Gemini v2 #3 and #15); the deletion rested on one HTML-only task that never used them |
| framework skills (commit 4 pointers) | nestjs, react-native, vercel-react, vercel-react-native, vue best practices; 7,408,486 bytes | restored in full (round 2); owner-decision removal candidates, not Policy 3b conversions; `scripts/check-pointers.py` removed |
| artifacts-builder | scripts/shadcn-components.tar.gz (19,967 bytes) and LICENSE.txt | restored (round 2): `init-artifact.sh` extracts the tarball |

## bytes.sh output

Run on the mini against branch HEAD 84f5cd2 (`~/agent-text-audit/bytes.sh`, raw output in the Gemini v2 packet notes). Values are bytes at the tag and at HEAD.

```
G1 skills/composio-skills                  2742874          0
G3 skills/nuxt                              104066          0
G3 skills/resend                            197268       6331
G3 skills/elysiajs                          161053       9494
G3 TOTAL                                    462387      15825
G5 skills/artifacts-builder                  45717      43078
G5 skills/pi-planning-with-files             48707      18253
G5 TOTAL                                     94424      61331
G2 832 wrapper dirs TOTAL                  2713101          0
whole tree: skills 52214133 -> 46279483; scripts 20998 -> 38189; .github 0 -> 336; tests 0 -> 15850; AGENTS.md 15992 -> 15992; CLAUDE.md 10924 -> 10924
whole tree TOTAL                           52262047   46360774   (5,901,273 bytes removed, 11.3 percent)
skill directories at HEAD: 525 (1359 at the tag; 834 still deleted)
```
