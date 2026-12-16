# Manual/GitHub API Research Fallback

Use this when the normal web-search/extract lane fails (for example Firecrawl credits/quota) but the task still needs current public evidence from repos, package registries, or docs.

## Trigger

- `web_search` or `web_extract` returns quota/payment/backend errors.
- The target evidence is likely available via GitHub repos, raw files, npm/PyPI metadata, package docs, or local checkouts.
- The research output should be preserved in the LLM Wiki, not left in chat.

## Workflow

1. **Stop retrying the failed search backend.** On Max's machine, Firecrawl quota failures are recurring; rotate sources instead of burning turns.
2. **Use direct sources:**
   - GitHub API: repo metadata, branches, commits, releases.
   - Raw GitHub URLs for `README.md`, docs, `SKILL.md`, package manifests, scripts.
   - Local checkouts under known project roots when present.
   - npm/PyPI registry metadata for package versions and install surfaces.
3. **Spawn focused research subagents for separable targets.** Example split: one subagent for `garrytan/gstack` + `gbrain`, one for `steipete/agent-scripts`, one for automation/cron audit.
4. **Collect source URLs and local facts separately.** Distinguish public repo facts from local install/version/path facts.
5. **Write a manual source page in the LLM Wiki:**
   - Path: `sources/YYYY-MM-DD-manual-github-<topic>.md`
   - `type: source`
   - `sources:` frontmatter includes public URLs inspected.
   - Include context explaining why the fallback path was used.
6. **Update any synthesis page that the new evidence changes.** Add the manual source to `sources:` frontmatter and a dated update section.
7. **Update `reports/websearch-ledger.md` with a `manual/github-api` row** so the vault records how evidence was gathered.
8. **Append to `log.md` and update `index.md`.**

## Report shape

- What failed: backend/tool and exact class of error.
- Sources inspected: URLs and local paths.
- Facts verified: versions, branches, health checks, commands run.
- Patterns/lessons: what changes future operation.
- Caveats: what was not verified or needs a separate operational change.

## Pitfalls

- Do not claim broad web coverage when only repo/manual sources were inspected.
- Do not update tools just because research found newer versions; separate research from operational changes.
- Do not create one-session skills for the findings. Put session detail here or in the relevant class-level umbrella's `references/` directory.
- Do not forget the wiki ledger: manual research still needs provenance.
