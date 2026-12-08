# Evidence class per deleted group (policy 3)

Policy 3 allows a deletion without scores only when (a) the text is verifiably stale or duplicated, (b) it was converted into a check that keeps the rule's intent, or (c) it is a dead reference. Byte figures below are the `TOTAL` base column of `~/agent-text-audit/bytes.sh` per group (HEAD column is 0 for all).

| group | skills | bytes (base) | evidence class | evidence | policy 3 |
|---|---|---|---|---|---|
| G1 `composio-skills` bundle | 1 dir (832 SKILL.md + 1 marketplace.json) | 2,742,874 | DUPLICATE, verified | all 832 SKILL.md share a git blob with the top-level twin of the same name (`git ls-tree` hash compare); one extra file, `.claude-plugin/marketplace.json` (owner ComposioHQ). The twins are group G2, also deleted, so the justification is G2's | (a) holds for the bundle; no code lost |
| G2 `*-automation` Composio wrappers | 832 | 2,713,101 | WRAPPER, verified | 832 of 832 SKILL.md name composio; 770 call `RUBE_SEARCH_TOOLS` (tool schemas come from the toolkit at runtime); each dir holds SKILL.md only (no scripts, no references) | (a) holds as wrappers of a runtime source. Restored two false matches: `billing-automation`, `changelog-automation` (standalone guides, no composio marker) |
| G3 vendored docs with an upstream marker | 3: nuxt, resend, elysiajs | 462,387 | VENDORED-MARKED | nuxt: frontmatter `source: Generated from https://github.com/nuxt/nuxt`; resend: `source: https://github.com/resend/resend-skills`, author resend; elysiajs: SKILL.md says always consult elysiajs.com/llms.txt for examples and API. Marker verified; content was not byte-compared to upstream (no network in this run) | (a) by marker; includes 24 example files (elysiajs 14 .ts, resend 1 .mjs) |
| G4 vendored library or vendor docs, no marker | 12: ai-elements, cloudflare, mcp-apps-builder, microsoft-foundry, reka-ui, remotion-best-practices, sandbox-agent, shadcn-ui, tsdown, turborepo, vue-debug-guides, vueuse-functions | 4,651,354 | RESTATES by inspection, UNVERIFIED | descriptions and bodies are library or vendor documentation; no machine-checkable upstream marker in the files | not met strictly; deletion kept on coordinator instruction, flagged for the reviewer. Includes 80 ai-elements .tsx files (477,876 bytes) and microsoft-foundry scripts |
| G5 near-duplicate losers | 2: artifacts-builder, pi-planning-with-files | 94,424 | DUPLICATE | artifacts-builder vs kept web-artifacts-builder: 4-gram Jaccard 0.997, both scripts have identical git blobs; pi-planning-with-files vs kept planning-with-files: Jaccard 0.87, both script pairs have identical blobs | (a) holds for artifacts-builder; 0.87 is near, not exact, for pi-planning |
| G6 dangling-path skills (commit 3) | 26 | 2,858,040 | DEAD-REFERENCES | each SKILL.md references files that never existed in its dir (`scripts/check-skills.py`, `deleted-commit3.txt`; per-skill missing paths in the commit 3 message and `check2.txt` data in the scorecard history) | not met: (c) removes dead references, not whole skills. Open item: restore these 26 and delete the dead references instead |

Also outside the 852: commit 4 reduced 5 lint-able skills to pointers (nestjs-best-practices 353,997 to 1,116 bytes; vercel-react-best-practices 171,914 to 952; react-native-best-practices 6,616,960 to 1,021; vercel-react-native-skills 155,046 to 710; vue-best-practices 110,569 to 860, all from bytes.sh). Policy 3(b) needs a registered check in this repo that keeps the rules; the lint configs live in consumer repos, so this is a gap too (see rules-to-checks.md, DELEGATED). Open item.

## bytes.sh output (group totals and whole tree, base tag vs HEAD)

```
## G1_composio_bundle
TOTAL                                                           2742874          0
## G2_automation_wrappers
TOTAL                                                           2713101          0
## G3_vendored_marked
TOTAL                                                            462387          0
## G4_vendored_unmarked
TOTAL                                                           4651354          0
## G5_duplicates
TOTAL                                                             94424          0
## G6_dangling_commit3
TOTAL                                                           2858040          0
## whole skills dir
TOTAL                                                          52214133   30360064
     483
path                                                         pre-agent-text-audit-2026-12-07       HEAD
skills                                                         52214133   30360064
scripts                                                           20998      33296
.github                                                               0        336
tests                                                                 0       7591
AGENTS.md                                                         15992      15992
CLAUDE.md                                                         10924      10924
TOTAL                                                          52262047   30428203
```
