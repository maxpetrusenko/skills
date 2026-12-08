# Evidence class per deleted group (policy 3), after the restores

Byte figures are `TOTAL` base-column values from `~/agent-text-audit/bytes.sh` (tag vs branch HEAD).

## Still deleted

| group | skills | bytes at base | bytes at HEAD | evidence class | evidence |
|---|---|---|---|---|---|
| G1 `composio-skills` bundle | 1 dir (832 SKILL.md + marketplace.json) | 2,742,874 | 0 | DUPLICATE, verified | all 832 SKILL.md share a git blob with the top-level twin of the same name; the twins are G2 |
| G2 `*-automation` Composio wrappers | 832 | 2,713,101 | 0 | WRAPPER, verified | 832 of 832 SKILL.md name composio; 770 call `RUBE_SEARCH_TOOLS` (tool schemas come from the toolkit at runtime); each dir holds SKILL.md only |
| G3 vendored with upstream marker | 3: nuxt, resend, elysiajs | 462,387 | 10,653 (code restored) | VENDORED-MARKED | nuxt `source: Generated from https://github.com/nuxt/nuxt`; resend `source: https://github.com/resend/resend-skills`; elysiajs says to consult elysiajs.com/llms.txt for examples and API |
| G5 near-duplicate losers | 2: artifacts-builder, pi-planning-with-files | 94,424 | 27,460 (code restored) | DUPLICATE | artifacts-builder vs web-artifacts-builder Jaccard 0.997, script blobs identical; pi-planning-with-files vs planning-with-files 0.87, script blobs identical |

## Restored after the policy review

| group | what | action |
|---|---|---|
| executables | 148 files, 11 skills, 965,459 bytes | all restored (policy 4) |
| G6 dangling-path skills | 26 skills, 2,858,040 bytes | restored; 103 dead-reference lines removed; check and tests added (policy 3c) |
| G4 unmarked vendored docs | 12 skills, 4,651,354 bytes | restored; listed in `gemini-response.md` as removal candidates for Max |
| false `*-automation` matches | billing-automation, changelog-automation | restored (standalone guides) |
| frontend-design, humanizer | 2 skills | restored (inconclusive, kept) |
| pointer skills (commit 4) | 5 skills, 7.4 MB cut to 4.6 KB | cut kept; `scripts/check-pointers.py` registered with tests |

## bytes.sh output

```
## G1_composio_bundle
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills/composio-skills                                          2742874          0
TOTAL                                                           2742874          0
## G3_vendored_marked
skills/nuxt                                                      104066          0
skills/resend                                                    197268       1159
skills/elysiajs                                                  161053       9494
TOTAL                                                            462387      10653
## G5_duplicates
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills/artifacts-builder                                          45717      11754
skills/pi-planning-with-files                                     48707      15706
TOTAL                                                             94424      27460
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills                                                         52214133   37909584
scripts                                                           20998      36250
.github                                                               0        392
tests                                                                 0      11301
AGENTS.md                                                         15992      15992
CLAUDE.md                                                         10924      10924
TOTAL                                                          52262047   37984443
     525

## G2 total = sum of per-directory bytes.sh rows for the 832 wrapper dirs (base, HEAD): 2,713,101, 0
```
