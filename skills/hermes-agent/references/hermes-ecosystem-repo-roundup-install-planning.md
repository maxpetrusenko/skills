# Hermes ecosystem repo roundups: install planning pattern

Use when Max points at an X/blog/listicle roundup of Hermes Agent ecosystem repos and asks to install or plan an install. These lists are usually mixed: official Hermes, docs, directories, dashboards, skills/plugins, forks, and separate deployments. Do not treat the list as one installable package.

## Proven workflow

1. Resolve every shortened/social URL first.
   - For X threads, `bird thread <url> --json` can extract the full text and `t.co` links even when the browser hides expanded anchors.
   - Resolve `t.co` with `requests.get(..., allow_redirects=True)` or curl before classifying repos.
2. Classify each repo before installing:
   - already-installed core repo
   - passive docs/index/reference
   - local observability UI
   - browser/admin control plane
   - Hermes skill/plugin
   - adjacent orchestration CLI
   - fork/replacement of Hermes
   - separate cloud/container deployment
3. Inspect read-only first via GitHub raw/API or shallow clone in a temp dir. Read at least README plus installer/package files (`install.sh`, `package.json`, `pyproject.toml`, `.env.example`, Docker/compose/Fly files).
4. Produce a saved plan before mutating anything when Max asks to plan first. Include install order, target paths, exact commands, validation, rollback, and explicit non-installs.
5. Install in risk order, not tweet order: passive/local read-only tools first; admin surfaces second; plugins only after manual review; forks/cloud deployments isolated only.

## 2026-05-02 roundup assessment

Source X post: `https://x.com/so_ainsight/status/2050590907444203666?s=20`

Resolved repos:
- `NousResearch/hermes-agent` — official Hermes; already installed on Max's mini at `/usr/local/bin/hermes` -> `~/.hermes/hermes-agent/venv/bin/hermes`; update separately, do not reinstall as part of roundup.
- `cclank/Hermes-Wiki` — Chinese architecture/docs wiki. Reference clone only; may lag current Hermes.
- `ksimback/hermes-ecosystem` — Hermes Atlas/directory/static site + Vercel APIs/RAG. Use live site/reference unless deliberately deploying.
- `xaspx/hermes-control-interface` — web admin/control plane. Useful but high privilege; localhost-only first, generated password/secret, no service on day one.
- `Romanescu11/hermes-skill-factory` — Hermes skill/plugin idea generator. Manual copy/review only; backs up `~/.hermes/skills` and `~/.hermes/plugins`; plugin API may drift.
- `ReinaMacCredy/maestro` — adjacent Bun/TypeScript multi-agent orchestration CLI, not Hermes-specific. Try in disposable repo first; avoid curl|bash/global `maestro install` until inspected.
- `nativ3ai/hermes-agent-camel` — fork/replacement with same package/CLI name and setup script that can symlink `hermes`, edit shell config, sync skills, and write env. Do not install over live Hermes; isolated clone/venv only, monitor mode if evaluating.
- `joeynyc/hermes-hud` — low-risk local Python/Textual TUI observability over existing `~/.hermes`. Best first install.
- `kaminocorp/hermes-alpha` — separate Docker/Fly cloud/security-agent experiment with web terminal; not a local add-on.
- `0xNyk/awesome-hermes-agent` — markdown directory; reference only.

Recommended order from that session:
1. `joeynyc/hermes-hud` under `~/Desktop/Projects/hermes-hud`, dedicated venv, `HERMES_HOME=~/.hermes`, project dir env set to Max's project root.
2. `xaspx/hermes-control-interface` under `~/Desktop/Projects/hermes-control-interface`, localhost-only, foreground `npm start`, generated credentials, no launchd/service until reviewed.
3. `Romanescu11/hermes-skill-factory` manual review/copy only.
4. Optional reference clones for wiki/awesome/atlas.
5. Never live-install `hermes-agent-camel` or `hermes-alpha` into Max's current Hermes.

## Pitfalls

- Vision can fail on X images under Gemini demand; rotate to `bird thread` + URL redirect resolution instead of looping image OCR.
- A repo README may contain placeholder clone commands or official-Hermes installer commands that do not install the fork being inspected. Read installer scripts before trusting README snippets.
- Web control interfaces for Hermes are effectively remote shells. Localhost first; do not expose them publicly just because they have a password.
- Forks with the same CLI/package name as Hermes are collision hazards for Max's live stack.
- Treat docs/index repos as research assets, not dependencies.
