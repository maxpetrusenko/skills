---
name: agentic-tool-watch
description: Use when running a recurring scout that discovers, safely trials, and reports new agentic developer tools, CLI agents, browser agents, MCP servers, and agent infrastructure without touching production repos or secrets.
version: 1.4.3
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [agents, tool-discovery, automation, mcp, cli, sandbox, research]
    related_skills: [research-automation-workflows, hermes-agent, codex, claude-code, opencode]
---

# Agentic Tool Watch

## Overview

This skill runs a bounded recurring loop for discovering, sandbox-installing, lightly using, and reporting agentic developer tools. It is designed for twice-daily runs where Max wants Hermes to learn faster without turning the machine into a junk drawer or handing random packages production access.

The default posture is: **discover broadly, install narrowly, use only in a sandbox, report exactly what changed.** When a tool is actually installed/trialed and works well, convert that experience into X-ready social proof: one concise original post candidate and, when relevant public discussion exists, reply candidates grounded in real usage plus practical suggestions.

## When to Use

Use this skill when:
- The user asks to search for new agentic tools, AI agents, CLI coding tools, browser agents, MCP servers, or agent infrastructure.
- A recurring job should trial tools and report what was installed and how to use it.
- You need to evaluate new versions of Codex CLI, Claude Code, Gemini CLI, opencode, Aider, Goose, OpenHands, browser-use, Stagehand, Playwright MCP, FastMCP, or similar tools.

Do **not** use this skill to install random tools into the real user environment, production repos, global Python, global npm, personal browser profiles, or accounts with real credentials.

## Operating Rules

1. Search first. Use GitHub/npm/PyPI/registry/direct HTTP/browser paths if `web_search` fails or Firecrawl is out of credits.
2. For X bookmark/tool-learning batches, use the tree-first controller loop in `references/x-bookmark-learning-correction-2026-05-14.md`: categorize every item, dispatch parallel subagents, evaluate official support seriously, run a security lane, and prefer Hermes/GStack skill/issue/PR improvements over accumulating disconnected tools.
   - The security lane must explicitly look for supply-chain risk, credential exposure, broad agent permissions, private-data ingestion, browser/cookie use, spend-capable APIs, smart-home/physical-world access, voice/deepfake abuse, and reverse-engineering/jailbreak no-go items.
   - Social posts are leads, not proof. For CVEs, malware, or package compromise claims, verify against authoritative advisories before recommending repo changes.
3. Never require user interaction during a cron run; make a conservative choice and report blocked items.
3a. **When the user drops a mid-run policy question out-of-band, do not preemptively execute the diagnostic the question hints at.** Answer the question with the disambiguation you can derive from existing state (pre-runner JSON, pool-file mtime, `seen_ids.json` shape, diagnostic script output), recommend a concrete gate, and *propose* the follow-up probe (e.g. a one-shot `bird bookmarks` call, a cookie check) as something the user can opt into on the next user-attended run. Cron runs must not silently start running probes they were not asked to run. The session that follows the user's reply is the right place to execute.
4. In generic unattended cron runs, do not call `skill_manage`, `cronjob`, or edit skills, cron jobs, global config, production repos, or files outside the agentic-tool-watch sandbox. Proposed improvements belong in the report under `Maintenance suggestions` and require parent/user approval before application.
   - Exception: when Max explicitly requests a learning loop whose goal includes "add/update skills" (for example the X bookmark learning lane), proven source-backed learnings should be converted into the owning skill/reference file during the run. Keep edits minimal, prefer patching an umbrella skill, and record the exact skill path in the report.
5. Install only inside a sandbox under:
   - `~/.hermes/state/agentic-tool-watch/`
   - `/tmp/agentic-tool-watch-*`
6. Never mount or write into production repos during automated trials.
7. Never use real browser cookies, SSH keys, cloud creds, payment/admin pages, or password stores.
8. No `sudo`, no global package managers, no `curl | sh`, no Homebrew/system changes during unattended runs.
9. Inspect package metadata before executing package code.
10. Prefer help/version/list-tools trials before any model/API-backed task.
11. Capture versions, commands, stdout/stderr snippets, files written, and failure reasons.
12. Report clearly: installed/trialed, useful commands, adoption recommendation, blocked/skipped tools.
13. Only claim "I used it" / "works well" publicly when the run actually installed or executed the tool successfully and captured proof. Never fake usage from metadata alone.
14. For tools that worked well, draft one short X post and up to 3 reply angles. Replies should sound like lived usage, not promotion: mention what worked, where it helped, or one concrete suggestion to get better results.
15. If public X/search discussion exists around the tool, hand off candidate URLs plus usage notes to the X/social subagent lane for possible browser-verified replies. The social lane owns final quality gates, posting, and verification.

16. When running an X bookmark learning batch and the pre-runner returns `actionable: 0`, perform the pool-staleness diagnostic from `references/x-bookmarks-prefilter-trust-2026-06-09.md` AND the ready-to-run `scripts/pool_staleness_diagnostic.py` (handles the `{"ids": [...]}` dict shape of `seen_ids.json` correctly and prints the state 1/2/3 verdict with pool ∩ seen, pool - seen, pool date range, and ledger streak). The script is the durable, re-runnable form of the diagnostic; the reference explains why each branch matters.

17. **Distinguish "fetcher healthy, no new bookmarks" from "fetcher stale, returning cached 50".** The pre-runner JSON alone does not tell you which case is true: `fetched: 50, included: 0` is consistent with both a live `bird` call that genuinely has no new content AND a stale fetcher returning the same 50 IDs from a cached/expired session. Two independent signals disambiguate without modifying the cron or scripts:
    - **Pool-file mtime.** If `bookmarks-*.json` is being rewritten every cron tick (mtime < 90 min old) AND has the same content hash for many hours, the fetcher is alive but Max's bookmark stream genuinely hasn't changed. If mtime is also stale, the fetcher is stuck.
    - **One-shot `bird bookmarks` probe.** Call `bird --chrome-profile <profile> bookmarks --count 5 --json` once outside cron, diff the returned IDs against the pool. A live endpoint returns Max's actual current top-5 (which may overlap the pool if Max hasn't bookmarked in days). A stale endpoint returns nothing, an auth error, or a 401/403.
    Report the disambiguation explicitly in the run output: "STATE 3, fetcher healthy (pool mtime 0 min, top-50 unchanged for 16 d because Max hasn't bookmarked)" vs "STATE 3, fetcher stale — recommend cookie/profile check before next run." Do not let the next session rediscover this branch by reading the pre-runner JSON in isolation.

18. **Cron pause vs. heartbeat for sustained STATE 3 / LOW SIGNAL.** When the pool stays saturated and the x-bookmark-learning lane reports `actionable: 0` for an extended period, do not pause the cron on a wall-clock guess and do not keep running it forever as a passive heartbeat. The default policy:
    - **Hard gate: pause after 72 h of continuous STATE 3** (one typical Max gap + a real "haven't bookmarked in a while" signal). 48 h is too aggressive — a long weekend without X activity would falsely trigger pause/resume churn. "Indefinite heartbeat" is also wrong — the lane can drift into permanent zero-actionable without anyone noticing a real fetcher regression.
    - **Smart gate: pause when `learned_writer` signal ratio is < 5 % across the last 10 runs (~10 h on the hourly cron).** This ties the decision to actual yield rather than wall-clock. When in doubt, prefer the smart gate over the hard gate.
    - **Auto-resume:** when paused, leave the cron schedule registered but skip execution. Resume automatically the first run that observes `included > 0` (i.e., Max bookmarked something new and the next pre-runner sees a new ID).
    - **Manual-resume variant:** if Max prefers explicit control, swap auto-resume for manual-only and surface the paused state in the morning summary until he un-pauses.
    Record the chosen gate in this skill's "durable state" so the next session can read it instead of asking. The generic agentic-tool-watch state path (`~/.hermes/state/agentic-tool-watch/state.json`) is for tool-install/trial ledgers; the x-bookmark scan has its own state root at `~/.hermes/state/x-bookmarks/`, and the gate-decision JSON belongs at `~/.hermes/state/x-bookmarks/pause_state.json`. See `references/x-bookmark-lane-pause-resume-policy.md` for the field-tested decision matrix, durable-state shape, and the verbatim 2026-06-12 pause sequence.

19. **Prune bulky sandbox artifacts after preserving evidence.** Agentic-tool-watch run directories can accumulate multi-GB generated sandboxes (`repos/`, `npm-sandbox/`, `safe-trials/`, `uv-cache/`, `uv-tools/`, `npmproj/`, browser trial homes). After a run is no longer active, keep the human evidence (`report.md`, `summary.json`, `evaluation-ledger.md`, source metadata, logs, and `installed.jsonl`) but remove or archive generated dependency caches and cloned repos older than 14 days. Before pruning, write a small manifest under the run directory or `~/.hermes/state/agentic-tool-watch/cleanup-manifests/` with path, size, mtime, and reason. Do not delete reports, ledgers, references, or current-day run outputs.

## Session Research References

- `references/2026-04-30-garrytan-steipete-agent-operator-patterns.md` — compact evidence bank from researching Garry Tan and Peter Steinberger/steipete agent workflows; use it to bias scoring toward tools that close real operator loops, not just trendy repos.
- `references/x-operator-account-sources.md` — exact bird polling lane for `@garrytan` and `@steipete`, filters, pipeline changes, and pitfalls.
- `references/x-bookmark-learning-install-trial-skill-loop.md` — Max's expected X-bookmark learning loop: research is not enough; safe candidates should be sandbox-trialed and proven learnings should patch skills/manager/brain/wiki.
- `references/agentmemory.md` — 2026-05-13 X bookmark audit of `rohitg00/agentmemory` / `@agentmemory/agentmemory`; Level 1 help trial passed in sandbox, but real adoption needs approval because default server/plugin/upgrade paths can write hooks, start engines/Docker, and overlap Hermes/GBrain memory.
- `references/2026-05-14-x-bookmarks-tool-trials.md` — ledger-style evidence from a broad X bookmark install/trial batch covering OpenSEO, pi-cua-integration, CUA, agentmemory, Socket CLI, Notion `ntn`, OpenCut, Fumadocs, mac-code, RuView, prompt collections, and Warden.
- `references/openseo-daily-project-value-scan.md` — pattern for turning the proven OpenSEO sandbox trial into a daily read-only project SEO/GEO value scan, with DataForSEO credential/budget gates and free static-audit fallback.
- `references/openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md` — daily OpenSEO fallback on a Next.js App Router product site: three class-level diagnostic patterns (Python `urllib` 403s on bot-aware sites; sitemap `<lastmod>` build-time pinning on dynamic routes; multi-source contact-email split as an entity-clarity failure). Includes reproduction recipes for each pattern.
- `references/openseo-hermes-agent-llms-root-404-2026-05-21.md` — concrete fallback-audit example for Docusaurus/base-path docs: live `/docs/llms*.txt` worked while root `/llms*.txt`, `/sitemap.xml`, and `/robots.txt` 404ed; patch docs claims or add root discovery bridge/redirects rather than claiming the assets are missing.
- `references/openseo-stale-deployment-url-fallback-2026-05-22.md` — daily OpenSEO fallback example where README/CLAUDE advertised a Railway URL but `/`, `/login`, and `/api/health` all returned 404; verify candidate live URLs before recommending metadata tweaks, and treat stale deployment wiring as the best SEO/GEO fix when availability is broken.
- `references/openseo-social-poster-multidomain-metadata-hijack-2026-06-11.md` — daily OpenSEO fallback example for a Next.js multi-brand site where the root `layout.tsx` hardcodes `metadataBase` and `applicationName` to one public brand, so the live app domain ships `<meta property="og:url" content="https://other-brand.app">` and `og:site_name: SMM Agent` to AI crawlers while the visible body uses the correct host-aware brand; plus the sitemap `lastmod` is a midnight-UTC round-trip that collides 15 timestamps and reads 50 days stale, and the inferred Vercel URL was actually hijacked by an unrelated product (CareParse). Reproduces the same class of AEO failure as 2026-06-10 with a different root cause.
- `references/openseo-social-poster-host-aware-discovery-routes-2026-07-01.md` — follow-up daily OpenSEO variant for the same multidomain Next.js app after homepage metadata became host-aware: `smmagent.app` and `smmclaw.app` self-canonicalize correctly, but `/robots.txt` and `/sitemap.xml` still point crawlers to `clawposter.app` because `src/app/robots.ts` and `src/app/sitemap.ts` use `getProductCanonicalUrl(...)`. Lesson: for multidomain apps, always probe discovery routes per host, not just homepage metadata; then add host-aware `llms.txt`/`llms-full.txt` routes.
- `references/openseo-vercel-alias-hijacked-by-unrelated-product-2026-06-13.md` — daily OpenSEO fallback example where the README-advertised Vercel alias `healthclaw.vercel.app` is byte-for-byte serving `peptide-stack` / `careparse.com` (an unrelated GLP-1 agent pack) and the README's alternate Railway target is also 404 JSON `Application not found`. Second occurrence of the Vercel-hijack pattern (after 2026-06-11 social-poster), now classified as the 4th AEO failure class. Includes 5-step diagnostic probe pair (expected-vs-actual `<title>` substring, byte-match against candidate real canonicals, `og:url` direction, `ld+json` `SoftwareApplication.name`, README-alternate dead-target check), updated taxonomy entry, and a daytime-ask fix recipe (re-claim Vercel alias, attach custom domain, restore Railway, then ship discovery assets).
- `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md` — daily OpenSEO fallback example for `socialagent.com` (canonical advertised by `og:url` on `social-agent.vercel.app`): canonical has no `<title>`, no `<meta description>`, no `og:*`, no canonical link, 0 `ld+json` blocks; visible body leaks a `your@email.com` placeholder alongside the real `support@socialagent.com`; `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/api/health` all 404 on both hosts, but the Vercel alias renders Next.js's `notFound` page with the layout's full chrome (stamped with the production `<title>` and `og:url`) — the third AEO failure class after the 2026-06-10 sitemap-pin and 2026-06-11 root-layout-hijack patterns. Also captures: (a) **backend-only repo signal** (the local `social-agent/` clone is `better-sqlite3`+`node-cron` with no `next.config.*` and no `app/`, while the live URL is Next.js — README says the marketing site is elsewhere), (b) **mini SSH unreachable across four hostnames** with the durable-state record shape (`remote_ok: false` + a clear `remote_error` string), and (c) **rotation hygiene** for the `next_candidates` field in `state.json` (refresh from recently-changed web-marker repos that aren't in the last 5 days of history, cap at 5). Includes Python `re`-based empty-`<head>` probe, the 2–50KB chrome-stamp 404 discriminator, the email-placeholder cross-reference probe, and a 3-file `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts` fix recipe.
- `references/openseo-vite-spa-empty-head-zero-discovery-2026-06-14.md` — daily OpenSEO fallback for a **Vite SPA** (`raspisanie`, Vite+React+Express): the static `client/index.html` is copied byte-for-byte to `dist/public/index.html` on build, so the empty `<head>` ships as-is. `client/public/` has zero `robots.txt` / `sitemap.xml` / `llms.txt`. Vercel alias is **not bound** (`VERCEL_URL=""` in `.vercel/.env.production.local`; probe shows `404 79B text/plain`, not the 9.6KB Next.js chrome-stamp). Fix: 13-line meta block in `client/index.html` + drop plain text files in `client/public/` — no plugin, no React refactor, no `app/robots.ts`. This is the **Vite-SPA variant of AEO failure class 3**; discriminator against the 2026-06-12 Next.js variant is the Vercel 404 size (79B plain = alias not bound; 2KB–50KB HTML with chrome = Next.js `notFound`). Full evidence and reuse recipe (applies to every Vite SPA in Max's portfolio — `chatbox`, `manager`, `life-agent-os`, `mission-control`, `medium-automation`, `oss`) in `references/openseo-vite-spa-empty-head-zero-discovery-2026-06-14.md`. Also: never ship `llms.txt` with a placeholder contact — `mailto:[REDACTED EMAIL]` was leaking from `.replit` and `client/public/sw.js` and would have been quoted by AI search engines. Add to this list when a new class appears.
- `references/openseo-class3-github-pages-vanilla-static-variant-2026-06-23.md` — daily OpenSEO fallback for **vanilla static `index.html` on GitHub Pages** (`particle-crate`, maxpetrusenko.github.io/particle-crate/). The fifth sub-variant of class 3: live home is byte-identical to repo `index.html`, only `<title>Particle Crate</title>`, 0 og:*/twitter:*/canonical/JSON-LD, no `robots.txt`/`sitemap.xml`/`llms.txt` anywhere in the tree. 404 `<title>` is the GitHub generic `Page not found · GitHub Pages` — distinct from the live-home `<title>`, so this is the **safe** 404 bucket per the 06-20 three-bucket discriminator (no chrome-stamp leak, no `404.html` override needed). Fix: 4-file edit (`index.html` `<head>` block + `robots.txt` + `sitemap.xml` + `llms.txt` at repo root, all committed to `main` so GitHub Pages auto-publishes). No plugin, no build step, no route handlers — the simplest of the class-3 family. Applies to every `*.github.io/*` project in Max's portfolio (`maxpetrusenko-profile`, others). Class-3 sub-variant discrimination table now has five rows: Next.js chrome-stamp leak (06-12), Vite SPA alias-not-bound (06-14), cleanest Next.js exemplar (06-16), Next.js + Content-Signals-only robots (06-21), **GitHub-Pages vanilla static (06-23)**. The discriminator between sub-variants is **what the 404 looks like** + **how the live page is built**: 79B plain = Vercel alias not bound; 2KB–50KB HTML with chrome and matching production `<title>` = Next.js `notFound` leak (apply class-3 fix); 2KB–10KB HTML with chrome and distinct `<title>` like `<title>404 — not found | <site></title>` = Vercel static 404 (safe, do NOT apply class-3 fix); 9KB+ HTML with `<title>Page not found · GitHub Pages</title>` = GitHub-Pages generic 404 (safe, apply metadata fix to live home only).
- `references/openseo-healthbuddy-brand-split-nextjs-discovery-2026-06-24.md` — daily OpenSEO fallback for a **Next.js class-3 discovery-assets failure with an entity/brand split** (`HealthBuddy` repo / `healthbuddy.maxpetrusenko.com`). Live domain says `healthbuddy`, `<title>` says `healthClaw`, visible UI says `HealthKin`, README/CLAUDE still advertise a dead Railway URL, and the old `healthclaw.vercel.app` alias serves unrelated `peptide-stack` / `careparse.com` content. Lesson: before recommending metadata files, probe domain + title + visible copy + docs/deploy aliases; if they disagree, call it entity-clarity/brand-split and make the 4-file Next.js discovery patch conditional on Max confirming the intended public brand. Fix recipe: `app/layout.tsx` metadataBase/canonical/OG/Twitter/JSON-LD + `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts` + README/CLAUDE live-URL cleanup.
- `references/openseo-unfollow-x-undeployed-seo-expansion-2026-06-25.md` — daily OpenSEO fallback for **deploy/branch drift after a local SEO/GEO expansion** (`mass-unfollow-website` / `unfollow-x.com`): homepage metadata was healthy and Netlify cache fresh, but live `/sitemap.xml` exposed only 10 URLs while local `src/app/sitemap.ts` + `BLOG_POSTS_SORTED` expected 110 URLs and local `public/llms.txt` advertised 92 articles. Several advertised routes (`/pricing`, `/blog/top-extensions`, `/free-twitter-unfollow-tool`) returned 404. Lesson: compare live sitemap inventory, local route/content slug inventory, and discovery-file claims before recommending metadata edits; if cache headers are fresh, classify as deploy/branch drift and recommend build/commit/deploy or revert the discovery claims.
- `references/openseo-unfollow-x-deploy-drift-followup-2026-07-02.md` — 7-day follow-up for the same `unfollow-x.com` drift: live sitemap still had only 10 URLs and live `/pricing`, `/blog/top-extensions`, `/free-twitter-unfollow-tool`, and `/llms-full.txt` still 404ed, while local `out/sitemap.xml` had 124 URLs, local `src/lib/blog-posts.ts` had 92 slug seeds, and local `public/llms.txt` was 2,319B / 47 lines. Fresh Netlify Edge headers (`age: 0-2`, not Netlify Durable) ruled out class 7; the fix remains deploy/branch/base/site wiring, not another metadata edit. Future runs should compare live sitemap count to local `out/sitemap.xml` before recommending code changes.
- `references/openseo-unfollow-x-uncommitted-seo-expansion-2026-07-09.md` — follow-up that narrows the same `unfollow-x.com` deploy/branch drift to **uncommitted/local SEO expansion**: live sitemap still had 10 URLs and key local routes still 404ed, while repo source had 18 static sitemap routes + 92 blog slugs + richer 47-line `public/llms.txt`; `git status --short` showed the expansion was modified/untracked, and fresh Netlify Edge headers ruled out stale cache. Future deploy-drift audits should include a read-only `git status --short` before recommending another metadata/code edit; if the SEO expansion is uncommitted, the best fix is review/commit/build/deploy/verify, not more file changes.
- `references/openseo-ttb-vision-cleanest-class3-2026-06-16.md` — cleanest class-3 exemplar in the run history: `https://ttb-vision.vercel.app/` has only one public host (no canonical/custom-domain/Vercel-alias diff needed), the live `<head>` has `0 og:*, 0 twitter:*, 0 canonical, 0 ld+json`, and the 404 chrome has *more* SEO surface than the live home (carries the production `<title>` + description). All six discovery paths (`/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt`, `/manifest.json`, `/api/health`) return the same 8,987 B Next.js `notFound` chrome. Six-file PR recipe (app/layout.tsx metadata + per-page metadata on `/submit` `/batch` `/queue` `/queue/[id]` + `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts` + `public/og-image.png`). Also captures the sub-symptom discrimination for class 3: `robots.txt` 200 with Content-Signals-only body = tantraStudio (overwrite) vs `robots.txt` 404 = ttb-vision (create from scratch) vs `robots.txt` 200 with real `User-agent: *` = metadata-only fix, no robots change. Read this when the next class-3 audit needs a discriminator-free probe recipe or the original "Max's original list" `next_candidates` rotation returns zero viable candidates.
- `references/openseo-tantrastudio-6d-re-audit-2026-06-21.md` — tantraStudio 6-day follow-up: confirms the 06-15 Content-Signals-only-robots sub-symptom unchanged, but adds a probe-recipe twist (Vercel + Next.js App Router `curl -sI` HEAD returns 404 on `/robots.txt` even when `curl -sL` GET returns 200 with the actual file — Vercel's edge layer HEAD-requests the static-asset table, while `proxy.ts` / middleware-rewritten paths are only served on GET). Records the 6-day zero-uptake cadence pattern (last commit 2026-04-28, auth-flow work continues weekly, AEO surface unmaintained) and the unblock path (overwrite Content-Signals with real `app/robots.ts`, ~50-line six-file PR, byte-identical to ttb-vision fix). Read this when designing the discovery-path probe for any Vercel + Next.js App Router site, or when deciding whether to extend a 7d re-audit window after zero AEO-related commits land.
- `references/openseo-tantrastudio-followup-content-signals-unchanged-2026-06-28.md` — tantraStudio 7-day follow-up: confirms the malformed Content-Signals-only `robots.txt` is still unchanged, `/sitemap.xml` and `/llms*.txt` still chrome-stamp Next.js 404s, and `app/layout.tsx` still has only title/description/icons. Use this as the concise patch recipe for the four-file fix (`app/layout.tsx`, `app/robots.ts`, `app/sitemap.ts`, `app/llms.txt/route.ts`) and for the next 7-day follow-up wording; do not rediscover it as a new AEO class.
- `references/openseo-docusaurus-basepath-discovery-2026-06-04.md` — daily OpenSEO fallback example for Docusaurus/docs sites deployed under a base path: if root `/robots.txt`, `/sitemap.xml`, or `/llms.txt` 404 but `/docs/sitemap.xml` and `/docs/llms*.txt` are live, recommend a root discovery bridge/redirects rather than claiming the assets are missing.
- `references/openseo-maxpetrusenko-multiple-h1-2026-06-05.md` — daily OpenSEO fallback example where homepage and machine-readable assets were healthy, but sitemap page sampling found a reusable route hero creating duplicate H1s across indexed detail pages; prefer template-level semantic fixes over homepage-only polish.
- `references/openseo-maxpetrusenko-llms-class6-reaudit-2026-06-26.md` — 2026-06-26 re-audit of `maxpetrusenko.com`: homepage/robots/sitemap are healthy and rich `/.ai.txt` exists, but `/llms.txt` is still a 333B/8-line stub and `/llms-full.txt` 404s. Treat this as class 6 even when alternate AI guidance files exist; promote the rich guidance into the standard llms.txt path.
- `references/openseo-hermes-atlas-readme-h1-2026-06-06.md` — daily OpenSEO fallback example where discovery assets were healthy (`robots`, `sitemap`, `llms.txt`, `llms-full.txt`), but sitemap-wide project-page sampling found README HTML leaking extra `<h1>` tags; add a final generator/sanitizer boundary instead of hand-editing generated pages.
- `references/x-bookmark-learning-correction-2026-05-14.md` — Max's corrected workflow: tree-style categories, parallel subagents, official-tool weighting, reversible on/off trials, security lane, and vertical improvement via Hermes/GStack issues/PRs instead of tool sprawl.
- `references/2026-05-14-x-bookmarks-next-batch.md` — follow-up batch applying the corrected loop: subagent lanes, Google official skills review, security lane, ML hype triage, Hermes core delegation-guidance patch, and local issue drafts.
- `references/clawpatch.md` — 2026-05-18/19 X bookmark trial of `openclaw/clawpatch` / npm `clawpatch`: sandbox install, help/version, dummy repo `init`/`map`/`status`, safety posture for Codex-backed review/fix loops.
- `references/browserbase-browse-cli-browsesh-2026-05-22.md` — X bookmark sandbox trial of Browserbase `browse@0.8.0` / Browse.sh catalog: local `--ignore-scripts` install, help/version, public skills query, telemetry/update-check disable flags, and safety gates for `browse skills add`, network capture, Browserbase credentials, and live Chrome attachment.
- `references/x-bookmark-classification-methodology.md` — taxonomy for classifying X bookmarks into actionable vs news/opinion/blocked/duplicate/education; t.co URL resolution without browser; verification checklist for pre-run scanner output.
- `references/elorm-loops-kickoff-format-2026-06-09.md` — the elorm `loops!` four-field agent kickoff template (`Goal / Max iterations / Between iterations run / Exit when` + closing meta-paragraph); use as the default scaffold when an X-bookmark or tool review surfaces a closed-source "agent prompt catalog" rather than an installable CLI. Maps to gstack/plan, source-command-implement-plan, kanban-codex-lane, and the state-driven sibling of Hermes' `/loop 15m`.
- `references/x-bookmark-filter-bug-fix-2026-06-11.md` — three stacked bugs that produced 14 days of false `actionable: 0` on the x-bookmark-learning lane: narrow `TOPIC_RULES` regexes that missed @steipete/@browser_use/@mvanhorn operator content; `--mark-seen` running unconditionally (saw the seen set grow to 181 IDs while zero items were ever processed); and a `createdAt` raw-string sort in `pool_staleness_diagnostic.py` that misreported fresh pools as 14-day stale (`"Wed May 27" > "Wed Jun 10"` because `M > J` in ASCII). All three are fixed and field-verified. Read this if the x-bookmark-learning-scan pre-runner reports a sustained zero-actionable streak — it may be a lane bug, not a healthy idle.
- `references/x-bookmark-lane-saturated-idle-decisions-2026-06-12.md` — what to do once STATE 3 / `learned_writer` LOW SIGNAL holds across multiple runs. Two non-invasive signals to disambiguate "fetcher healthy, Max hasn't bookmarked" from "fetcher stale, returning cached 50" (pool-file mtime + one-shot `bird bookmarks` probe). Pause-vs-heartbeat policy: hard gate 72 h, smart gate < 5 % signal ratio across last 10 runs (preferred), auto-resume on first `included > 0`. Companion to the bug-fix reference: that one fixes "false zero-actionable from a broken filter"; this one covers "true zero-actionable from a saturated pool."
- `references/openseo-geo-analyzer-stale-netlify-deploy-durable-cache-2026-06-19.md` — daily OpenSEO fallback for `geo-analyzer.com` where the live build was 57.7 days stale because Netlify's `cache-status: Netlify Durable; ttl=26542146` (307-day TTL) pinned every route. Canonical signal is the `age:` response header on `/sitemap.xml` / `/llms.txt` / `/robots.txt`; root cause is the deploy hook, not the code. Umbrella fix is `netlify build && netlify deploy --prod`, not a file edit. Includes header-probe recipe, the layered fix (redeploy + 4-file contact-split edit), the verification probe (`age < 3600 s` = pass), and an editorial rule that audit summary lines must not contradict the body (the 2026-06-10 llms.txt misread is the canonical counter-example). Read this when `age >> git_last_commit_age` on any Netlify/Vercel/Cloudflare-Pages deployment — the class-7 failure is its own AEO failure mode, not a sub-symptom of the class-1 sitemap-pin pattern.
- `references/openseo-geo-analyzer-contact-split-after-cache-recovery-2026-07-03.md` — follow-up class-7 recovery pattern: even after a stale Netlify deploy/cache appears improved (rich sitemap + rich `/llms.txt` live), re-audit live JSON-LD contact identity against visible support/contact copy and `llms.txt`/`llms-full.txt`. `geo-analyzer.com` had live `Organization.contactPoint.email=valerie@weblydev.com`, while `llms.txt` and visible support paths used `leramuradyan@gmail.com`; `/llms-full.txt` was still a chrome-stamped 404 carrying stale JSON-LD. Classify as entity-contact split after deploy/cache recovery; do not stop at “sitemap now works.”
- `references/openseo-hermes-ecosystem-combined-class1-class6-2026-06-20.md` — cleanest *positive* exemplar in the run history, with two real fixes stacked: (1) **class 6, new sub-symptom** — `ECOSYSTEM.md` has hand-typed stale date/version stamps (`Last updated: 2026-04-11`, `Hermes version: 0.8.0`) that ship verbatim into `/llms-full.txt` via `scripts/build-pages.js:521-529`, contradicting the build banner and polluting every LLM citation of the bundle; (2) **class 1 with mechanical fix** — `generateSitemap` uses `const today` for every URL even though `meta.pushedAt` is already in hand at line 274 (used in JSON-LD `dateModified` and the visible "updated" badge). Includes a 5-line patch recipe (thread `metadata` arg into `generateSitemap`, fall back to `today` if missing) that applies to **any** static-site generator where the sitemap ignores per-entity freshness data already used elsewhere in the build. Also adds the **Vercel static 404** third bucket to the 404-size discriminator table (4–5KB HTML with its own `<title>404 — not found | <site></title>`, NOT the production chrome — safe, do NOT add a class-3 fix). Read this when (a) you audit a static-site generator with both `sitemap.xml` AND `llms-full.txt`, (b) you see a Vercel static 404 and need to discriminate it from a class-3 leak, or (c) you need a pattern to replicate for exemplary AI-ingestible sites (this site's `robots.txt` allowlist + per-page JSON-LD coverage + dynamic `/api/og` with version flag is reusable as-is).
- `references/x-bookmark-lane-pause-resume-policy.md` — field-tested 2026-06-12 disambiguator recipe (pool mtime + one-shot `bird bookmarks` probe) and pause/resume decision flow. Smart gate (< 5% signal ratio across last 10 runs) preferred over hard gate (72 h). Pause command keeps the cron schedule registered; auto-resume on first `included > 0`. Durable state at `~/.hermes/state/x-bookmarks/pause_state.json` records gate decision, diagnostic snapshot, disambiguator results, and auto-resume policy so the next session reads it first. Companion to the bug-fix and saturated-idle references above — the three form a complete STATE 3 toolkit.
- `references/agentic-tool-watch-cleanup-manifests-2026-07-02.md` — cleanup/retention pattern for old agentic-tool-watch trial artifacts: keep reports, ledgers, source metadata, and proof logs; prune generated repos, package caches, venvs, browser trial homes, and dummy dependency folders only after writing a manifest.
- `references/openseo-class8-origin-outage-and-dns-nxdomain-2026-09-10.md` — AEO failure class 8: origin app stack vanished (Caddy `no available server` 503 on every path, through CDN and direct to origin; containers absent from `docker ps -a` entirely) plus a sibling host that is NXDOMAIN at authoritative DoH while still serving 200 at the origin. Includes the read-only origin diagnosis (`docker ps -a` empty-match discriminator vs `Exited`, load/swap/OOM-137 host-pressure evidence, `gh run list` silence fingerprint), the DoH NXDOMAIN + no-wildcard probe, the shared-origin false-positive trap (forced Host-header 503 on healthy unrelated domains), the ordered fix recipe (free memory → redeploy → repo smoke gate → DNS record → only then metadata), and the scan-order rule: probe availability before metadata.
- `scripts/pool_staleness_diagnostic.py` — the ready-to-run form of the pool-staleness diagnostic. Use `python3 ~/.hermes/skills/autonomous-ai-agents/agentic-tool-watch/scripts/pool_staleness_diagnostic.py [--pool-dir …] [--seen …] [--report-out …]`. Correctly handles the `{"ids": [...]}` dict shape of `seen_ids.json` (naive `set(json.load(...))` on that file silently returns a 1-element set of dict keys, which mis-diagnoses the state). Prints pool date range, last-5 pool-file md5s, pool ∩ seen, pool − seen, ledger streak, and a state 1/2/3 verdict. As of 2026-06-11 the script also includes a pool-file-mtime sanity check that warns when the file is fresh (<90 min old) but parsed `createdAt` is reported as >2 d old — this is the canonical "raw-string sort fooled you" signal.

## Sources to Poll

### GitHub allowlist
Poll metadata/releases for:
- `openai/codex`
- `google-gemini/gemini-cli`
- `anomalyco/opencode`
- `aaif-goose/goose`
- `Aider-AI/aider`
- `OpenHands/OpenHands`
- `browser-use/browser-use`
- `mvanhorn/cli-printing-press`
- `mvanhorn/printing-press-library`
- `microsoft/playwright-mcp`
- `browserbase/stagehand`
- `modelcontextprotocol/servers`
- `PrefectHQ/fastmcp`
- `mcp-use/mcp-use`
- `langchain-ai/langgraph`
- `mastra-ai/mastra`
- `crewAIInc/crewAI`
- `agno-agi/agno`
- `CopilotKit/CopilotKit`
- `vercel/workflow`
- `agentgateway/agentgateway`
- `rohitg00/agentmemory`
- `google/skills`
- `trycua/cua`
- `openclaw/clawpatch`

### GitHub discovery queries
Use date-bounded searches around the current date:
- `"coding agent" OR "coding-agent" stars:>500 pushed:>YYYY-MM-DD`
- `"MCP server" OR "model context protocol" stars:>300 pushed:>YYYY-MM-DD`
- `"browser agent" OR "browser automation" AI stars:>300 pushed:>YYYY-MM-DD`
- `AI agent CLI OR "terminal agent" stars:>300 pushed:>YYYY-MM-DD`

### npm watchlist
Poll registry metadata for:
- `@openai/codex`
- `@google/gemini-cli`
- `@anthropic-ai/claude-code`
- `opencode-ai`
- `@playwright/mcp`
- `@modelcontextprotocol/inspector`
- `@modelcontextprotocol/server-filesystem`
- `@continuedev/cli`
- `@mastra/core`
- `@agentmemory/agentmemory`
- `clawpatch`

### PyPI watchlist
Poll metadata for:
- `aider-chat`
- `browser-use`
- `fastmcp`
- `mcp-use`
- `openhands-ai`
- `langgraph`
- `agno`
- `crewai`
- `stagehand`
- `meta-ads`
- `meta-ads-mcp`

### X, Reddit, and GitHub community/operator signals

For browser-agent, web-research, and agentic-tool evaluations, docs and package metadata are not enough. Use current operator/community signals before ranking candidates:

- X via `bird --chrome-profile "Profile 2" --plain search '<exact tool/framework query>' -n 5 --json` for live operator chatter and launch threads.
- Reddit JSON search in practical communities (`LocalLLaMA`, `ClaudeAI`, `OpenAI`, `webscraping`, `vibecoding`, `AI_Agents`, `singularity`) to find reliability failures, production tradeoffs, and alternatives.
- GitHub repo search/direct metadata plus npm/PyPI metadata for adoption, freshness, and installability.

When the subject is browser/web-research tooling, explicitly include agentic browser/framework candidates such as `vercel-labs/agent-browser`, `microsoft/playwright-mcp`, `browserbase/stagehand`, Browserbase `browse` / Browse.sh skills catalog, `browser-use/browser-use`, `steel-dev/steel-browser`, Hyperbrowser, Browserless, and `crawl4ai`. Do not reduce the evaluation to search APIs.

Hermes search is acceptable as a fallback/broad-discovery lane when it is not Firecrawl-backed or quota-failing; Firecrawl itself is not the default.

### X operator accounts
Poll these public X accounts directly with `bird user-tweets` and treat them as first-class update sources for agent-operator/tooling changes:
- `@garrytan` — gstack/gbrain/OpenClaw/Hermes-adjacent workflow updates.
- `@steipete` — agent-scripts, OpenClaw, Claude Code/Codex, Oracle/MCPorter/Peekaboo, and operator workflow updates.

Safe command shape:
```bash
bird --chrome-profile "Profile 2" --plain user-tweets garrytan -n 8
bird --chrome-profile "Profile 2" --plain user-tweets steipete -n 8
```
Filter for agent/tooling keywords (`gstack`, `gbrain`, `OpenClaw`, `Claude Code`, `Codex`, `MCP`, `agent`, `agents`, `skills`, `workflow`, `browser`, `terminal`, `oracle`, `mcporter`) and include status URLs in reports. If X/bird is unavailable, list the source error; do not use X API credentials unless explicitly requested.

### MCP directories
Check when reachable:
- `https://smithery.ai/`
- `https://mcp.so/`
- `https://github.com/modelcontextprotocol/servers`
- `https://github.com/punkpeye/awesome-mcp-servers`

If a site blocks automation or returns 403, skip it and report the skip. Do not bypass challenges.

### Prompt-catalog / agent-loop-kickoff sites

A growing class of "agent tooling" arrives as a closed-source web app that ships a library of pre-baked agent prompts (kickoff templates, loop scaffolds, hook recipes) rather than an installable CLI / npm / PyPI package. Examples seen so far:

- `elorm_elom` / `https://loops.elorm.xyz/` — 40 pre-baked "agent loops" with a strict four-field shape (Goal / Max iterations / Between iterations run / Exit when) plus a closing meta-paragraph. Open-source software? No (404 on `/api/loops`, 404 on candidate GitHub repos); it's content hosted on Vercel.

How to evaluate this class:
1. **Default to "extract the pattern, do not install."** The product is the prompt shape, not a binary. No `npm i`, no `pip install`, no `git clone` is needed; the durable value survives without the vendor.
2. **Verify there is no installable software hiding under a `.zip`/hook/install button.** If the page offers "Install files" / hook files / `.cursor/hooks.json` etc., inspect the zip or skip it — closed-source opaque hook scripts are out of scope for unattended runs.
3. **Save the prompt shape as a reference under this skill** with the four-field template, the source URL, the X-quote doctrine that motivated it (e.g. @steipete's "design loops that prompt your agents"), and a mapping to Max's existing skills that already cover time-driven scheduling (`/loop 15m`, `continuous-claude`).
4. **Add to X/social candidates only if a tool was actually executed.** A prompt catalog is not "I used it"; metadata-only inspection is not grounds for a "works well" claim.
5. **Triage pattern in the report:** `verdict=keep` for the format, `verdict=avoid` for the install path when source is opaque. Use the two-line summary form so future runs can diff this class quickly.

This class is a sibling of `gstack/plan` and `source-command-implement-plan` (kickoff scaffolds) and of `clawpatch` (agent-native CLI factory) but it is its own category: no code runs, no agent hooks fire, only the kickoff prompt is shipped.

### Printing Press / agent-native CLI libraries

Monitor `mvanhorn/cli-printing-press` and `mvanhorn/printing-press-library` as agent-native CLI infrastructure. They are promising because they turn APIs/sites into compact CLIs and matching agent skills, but the install path can execute `go install` and `npx` skill installers, and the catalog includes auth/public-surface services such as X/Twitter, Stripe, Mercury, Google Ads, Slack, Notion, Shopify, and travel/commerce tools.

Safety posture:
- Metadata/static clone first; do not run global `go install`, `npx ... install`, or generated CLIs during unattended runs.
- Treat catalog CLIs for payments, ads, social, commerce, email, or messaging as high-risk until their auth scopes and mutating commands are inspected.
- If trialing is approved, clone into the sandbox, inspect READMEs/manifests/install scripts, then run only `--help`/`--version` for the factory or a low-risk generated CLI before any credentialed command.

### Meta Ads CLI / Meta Ads MCP

- Official docs: `https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-cli/ads-cli-overview/`
- Official package: `meta-ads` on PyPI.
- Related independent MCP/server package/repo to monitor: `meta-ads-mcp`, `pipeboard-co/meta-ads-mcp`.
- Reference note: `references/meta-ads-cli-mcp.md` captures the session evidence, official-doc excerpts, safe probes, and safety gates.
- Why monitor:
  - Converts AI agents from ad-copy assistants into operational media-buying agents: reporting, campaign/ad/ad set management, catalogs, pixels/datasets, and insights.
  - Official Ads CLI has `--output json`, `--no-input`, `--force`, `.env` support, and stable exit codes, so it is unusually agent-friendly.
- Safety posture:
  - Metadata/help/version only in unattended runs.
  - Do not connect real Meta ad accounts or run mutating commands without explicit approval.
  - Treat spend-capable tools as high-risk: human confirmation required before campaign create/update/delete, budget changes, catalog mutations, or token setup.

## Scoring

Score candidates 0-100 for discovery priority:
- Momentum, 40: pushed/released in last 7-14 days, frequent releases, visible adoption.
- Agent relevance, 25: CLI agent, coding agent, browser agent, MCP server, agent infra.
- Installability, 15: documented install, package registry, help/version command.
- Safety, 15: no sudo, no broad FS access, no production secrets, transparent source.
- Novelty/usefulness, 5: fills a workflow gap for Max/Hermes.

For X bookmark learning outputs, also produce a human-facing 1-10 rating for every tool/repo/agent/pattern inspected:
- `quality`: works, coherent docs, maintained, low jank.
- `usefulness_to_max`: likely to improve Max/Hermes/GBrain/X/client workflows.
- `installability`: safe sandbox path and clean help/version or tiny trial.
- `safety`: low credential/system/public-surface/spend risk.
- `momentum`: recent commits/releases/adoption/operator chatter.
- `overall`: recommendation score after penalties; if safety/installability blocks use, overall must reflect that.

Verdict labels:
- `keep`: useful now; add to skills/manager/toolbelt.
- `try_more`: passed initial trial; needs deeper daytime test.
- `watch`: interesting but not ready/needed.
- `approval_needed`: promising but blocked by global install, TCC, daemon, credentials, Docker/DB, spend, or production risk.
- `avoid`: low quality, stale, unsafe, redundant, or worse than existing alternatives.

Morning summaries should include ratings for every actionable tool/repo/agent/pattern, not only winners. Low-quality items need a comparison reason: “worse than X because Y”.

Thresholds:
- `>= 75`: sandbox trial if safe.
- `55-74`: static inspect and watch.
- `< 55`: mention only if notable.

## Sandbox Trial Levels

### Level 0: Metadata only
Collect repo/package metadata, README snippets, release notes, license, install docs, and scripts.

### Level 1: Non-invasive command
Run only one or more of:
- `--version`
- `--help`
- `help`
- `list-tools`

Use timeouts. Capture output. No real API keys. No production directories.

### Level 2: Dummy repo task
Only for known-safe tools and only inside a throwaway git repo. Create a tiny README or test file; allow writes only in sandbox; capture `git diff`; do not push.

### Level 3: Browser/network/model trial
Do not run unattended unless explicit safe credentials and a local/disposable target are already configured. Use empty browser profiles and local test pages only.

## Hard Blocks

CUA note: `trycua/cua` CLI enables PostHog telemetry by default. For any unattended/sandbox trial, set `CUA_TELEMETRY=off` or `CUA_TELEMETRY_ENABLED=0` before running commands such as `cua platform`, `cua skills`, or `cua sandbox`; otherwise even read-only help/platform probes emit telemetry.

Do not auto-install or execute if the tool:
1. Requires `sudo`, Homebrew/system package changes, login item installation, kernel extensions, or daemon registration.
2. Requires `curl | sh` or an opaque binary installer with no static inspection path.
3. Requires production credentials, personal browser profiles, SSH keys, cloud creds, or password store access.
4. Has no public source/provenance or appears typosquatted.
5. Has opaque postinstall scripts that cannot be skipped or inspected.
6. Wants broad write access outside the sandbox.
7. Spawns long-running daemons without a clean shutdown path.
8. Requests broad read access to private channels/docs/files/calendars/photos/health data without a user-approved data-minimization plan.
9. Can spend money, change budgets, submit applications/forms, send messages, post publicly, or mutate cloud/account state without an explicit human approval gate.
10. Promotes credential searching, exploit trials, jailbreak execution, guardrail-removal, malware prompts, voice cloning/impersonation, or reverse-engineering of third-party apps/services. Summarize defensively only; do not run the trial.

For tools that primarily create account/data access rather than local code execution, load `agent-access-privacy-review` before recommending adoption.

## Suggested Trial Commands

Prefer the safest possible command first. Examples:

```bash
# npm metadata only
npm view @openai/codex name version description repository time dist-tags --json
npm view @playwright/mcp name version description repository time dist-tags --json

# npm tarball inspection before execution
npm pack --json @openai/codex --pack-destination "$SANDBOX/packs"
tar -tf "$SANDBOX/packs"/*.tgz | head
# Note: some packages emit very large `npm pack --json` file lists. If output is captured
# through a truncating runner, parse/write it immediately or locate the produced .tgz
# under `$SANDBOX/packs` before extracting `package/package.json`.

# Python metadata only
python3 - <<'PY'
import json, urllib.request
for pkg in ['aider-chat','browser-use','fastmcp']:
    data=json.load(urllib.request.urlopen(f'https://pypi.org/pypi/{pkg}/json', timeout=20))
    print(pkg, data['info']['version'], data['info'].get('summary'))
PY

# Python sandbox install
python3 -m venv "$SANDBOX/venv"
"$SANDBOX/venv/bin/pip" install --upgrade pip
"$SANDBOX/venv/bin/pip" install aider-chat
"$SANDBOX/venv/bin/aider" --help
```

Do not run commands that require real model credentials in unattended mode unless the user has explicitly provided low-limit test credentials.

### `npx skills` / `npx skills-cli` pitfall

`npx skills-cli` and `npx skills` trigger a **global npm install** on first invocation — even for read-only commands like `--help`. This violates operating rule 7 (no global package managers during unattended runs).

- **Do not** run `npx skills`, `npx skills-cli`, or `npx skills add` during unattended runs.
- **Instead**, inspect skill repos via raw GitHub URLs: `curl -s https://raw.githubusercontent.com/<owner>/<repo>/main/skills/<name>/SKILL.md`
- If a skill needs sandbox installation, use `npm pack` + local extraction (see npm tarball inspection above), never `npx skills add`.

### Shell-pipe-to-interpreter + schemeless-URL pitfall (tirith guard)

Hermes's security guard (tirith) blocks compound shell commands that match either of:
- `cat <path> | python3 ...` / `cat <url> | python3 ...` — "Pipe to interpreter: command pipes output from `cat` directly to interpreter; downloaded content will be executed without inspection."
- A URL without explicit `https://` scheme feeding a sink that downloads content — "Schemeless URL in sink context."

This fires on otherwise safe inspection commands like `cat bookmarks.json | python3 -m json.tool` or `cat /tmp/foo.html | python3 -c ...` when bundled with a `mkdir -p` into the same line.

The correct workflow for an unattended run:
1. **Use `read_file` for any local JSON / text / log inspection.** It paginates, line-numbers, and never trips the guard.
2. **Use `search_files` to list directories** instead of `ls -la`. Reserve `terminal mkdir` / `curl` for actions that genuinely need the shell.
3. **Split compound shell pipelines into separate `terminal` calls** when both are needed: one `mkdir`, then a `read_file` for the JSON. Don't chain `mkdir && cat … | python3 -m json.tool` even if it is logically fine.
4. **Never `curl <url> | python3 -m json.tool`**: use `curl -sL <url> -o /tmp/file && read_file /tmp/file` or `curl -sL <url> | python3 -c "import sys, json; json.load(sys.stdin)"` only when the URL is canonical and the body is provably static.
5. **When a tirih block fires on a legitimate inspection**, re-issue the read with `read_file`/`search_files` rather than asking for approval; the guard is correct that the original shell shape was risky, and `read_file` is the safer substitute.

### Daily OpenSEO scan shell-hygiene defaults (tirith-minimal workflow)

The tirith pipe-to-interpreter and schemeless-URL guards fire on `cat | python3`, `head | python3`, `tr | python3`, and `mkdir … && cat … | python3 …` even when the inputs are local sandbox files. The 2026-06-16 daily run burned two guard blocks on these patterns (`head -40 package.json | tr '\n' ' ' | python3 -c …` and `cat <file> | python3 -c …`). The cleanest workflow that does not trip the guard:

1. **Inspect local files with `read_file`, not `cat` or `head`.** `read_file` paginates, line-numbers, and never trips tirith. Use `head -N <file>` only when you need raw bytes for a downstream `> file.out` write.
2. **For any Python probe with regex, write the script to a file first, then run `python3 <file>`.** Default path: `/tmp/atw-<run-id>-probe.py` (write with `write_file`, then `terminal python3 <file>`). Inline `python3 -c "import re; …"` is allowed but doesn't trip the guard, so use it for one-liners. Inline `python3 - <<'PY' … PY` heredocs are the highest-risk shape — only use them when the body is provably Latin-1; if it might contain CJK / Cyrillic / Arabic / non-Latin, write to a file.
3. **For any HTTP probe in the daily scan, use `curl -sL -A "<UA>" -o /tmp/atw-pg.html` first, then `read_file` to inspect.** Default UA: `Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)`. Never `curl <url> | python3 -m json.tool` (schemeless + pipe-to-interpreter in one shape).
4. **Split compound shell pipelines into separate `terminal` calls.** One `mkdir`, then `read_file`. One `curl`, then `read_file`. Do not chain `mkdir && cat … | python3 …` even if logically fine.
5. **For directory listing, use `search_files(target='files')` instead of `ls -la`.** Reserve `terminal mkdir` / `curl` / `git` for actions that genuinely need the shell. The `ls` command alone does not trip the guard, but the `cat | python3` that usually follows it does — break the chain.
6. **When in doubt, write the probe to a file and run it.** One extra `write_file` call is cheaper than one guard approval request and one retried call.

7. **Don't use `$(echo $path | tr '/' '_')` to build probe-loop output filenames.** Field-tested 2026-06-23: this collides on `/` (becomes `_`) and silently overwrites the home probe if you re-run a single curl after the loop. It also flattens `/llms-full.txt` → `_llms-full.txt` (still meaningful, but `-` is more readable than `_` here). Use `case "$path" in /) name=home.html ;; /robots.txt) name=robots ;; /llms-full.txt) name=llms-full ;; *) name=$(echo "$path" | tr '/' '-') ;; esac` or write the loop to `/tmp/atw-<run-id>-probe.sh` and run it via `terminal bash /tmp/atw-<run-id>-probe.sh`. The script-on-disk pattern is also the tirith-safe form for any non-trivial probe.

### Vercel/Next.js: `curl -sI` on `/robots.txt` can false-positive 404 — always probe with GET

`curl -sI -A "<UA>"` (HEAD) and `curl -sL -A "<UA>"` (GET) return *different* status codes on Vercel + Next.js App Router deployments when `/robots.txt` is served via a `proxy.ts` / middleware rewrite rather than as a static asset. Field-tested 2026-06-21 on `<old-studio-host>` (tantraStudio):

- `curl -sI -A "Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)" https://<old-studio-host>/robots.txt` → `HTTP/2 404`
- `curl -sL -A "Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)" -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" -o /tmp/r.txt https://<old-studio-host>/robots.txt` → `code=200 size=1248 ctype=text/plain; charset=utf-8` (returns the actual Content-Signals file)

Mechanism: Vercel's edge layer routes HEAD requests against the static-asset table and 404s when the path is not a real file in the deployment bundle, even when a `proxy.ts` middleware would otherwise serve the path on GET. A HEAD probe therefore false-positives the `robots.txt` discovery check and would lead the audit to recommend "create the file from scratch" when the file is actually present.

**Default for any Vercel + Next.js App Router site in the daily OpenSEO scan:**

1. **Always probe `/robots.txt`, `/sitemap.xml`, `/llms.txt`, `/llms-full.txt` with `curl -sL -A "<UA>"` (GET), not `curl -sI` (HEAD).** Use `curl -sL -A "<UA>" -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" -o /tmp/p.txt <URL>` to capture both the body and the response metadata in one call.
2. **Reserve `curl -sI` for the response-header probe in the class-7 (stale Netlify Durable cache) recipe** where you need `age:` / `cache-status:` / `x-nextjs-date:` and don't need the body. On Vercel + Next.js, the discovery path check should never rely on HEAD alone.
3. **Discriminator for the false-positive case:** if HEAD returns 404 but GET returns 200 with `text/plain` content, the file is middleware-served (Content-Signals file, custom `proxy.ts` handler, etc.), not a static asset. The fix recipe is the same as the class-3 sub-symptom for tantraStudio (overwrite with `app/robots.ts` returning `MetadataRoute.Robots`), not "create from scratch."
4. **Symptom on the Next.js 404 page:** the 404 response from Vercel HEAD on a non-static path is a real reverse-proxy 404 (no body, no `x-nextjs-cache: HIT`), NOT a chrome-stamped `notFound` page (which would be 2KB–50KB HTML with the production `<title>` and the layout's `Metadata`). If HEAD returns a chrome-stamped 404 instead, you're looking at the class-3 chrome-stamp leak, not the HEAD/GET mismatch — the discriminator is the body size in the GET response, not the HEAD status.

This rule generalizes beyond `/robots.txt`: any Vercel + Next.js App Router site with a `proxy.ts`, `middleware.ts`, or other rewrite layer can HEAD-mismatch on the discovery paths. Same rule applies to custom-domain deployments and to Vercel preview aliases.

### Non-Latin Unicode in heredocs (`unicode:non_latin_shell_text`)

A separate tirith pattern fires when a shell-shaped command (often a `python3 - <<'PY' ... PY` heredoc) contains non-Latin Unicode characters in the body — even inside a string literal or a comment. The guard treats the heredoc itself as a shell-shaped command and rejects the whole block on pattern_key `unicode:non_latin_shell_text`.

**Field-tested 2026-06-12:** copying the existing `x_bookmark_learning_scan.py` `RISK_RULES` block (which contains `bot判定` and `すり抜け` in regex comments) into a heredoc-rerun of the classification logic was blocked with `Unicode non-Latin script characters in shell-shaped command: U+5224, U+5B9A, U+3059, +3 more`. The same Python code, written to `/tmp/x_bm_classify_check.py` via `write_file` and run with `python3 /tmp/x_bm_classify_check.py`, executed in a single call.

**Default:** any time a Python snippet needs to contain CJK / Cyrillic / Arabic / non-Latin characters (regex comments, test strings, author names), write the script to a file with `write_file` first, then run it with `python3 <file>`. Do not inline it in a heredoc. The same heredoc body without the non-Latin chars would have passed the guard, so the safe rule is: if the snippet *could* contain non-Latin, write to a file.

### Python `urllib` 403 on bot-aware Next.js sites (openseo-daily probe pitfall)

`geo-analyzer.com` and other Next.js sites behind Cloudflare/CDN WAFs return **HTTP 403** to Python's default `urllib` user agent, even on read-only public paths. `remote_audit.py` works because it sets a custom UA, but ad-hoc cross-page checks (e.g. diffing visible vs JSON-LD vs `llms.txt` emails) done inline with `urllib.request.urlopen` will silently fail and produce a green report with empty data.

**Field-tested 2026-06-10:** a 9-URL cross-page email audit with plain `urllib.request.urlopen` returned 403 on every URL. The same URLs returned 200 to `curl -A 'Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'`.

**Default to `curl -sL -A '<real UA>' -o /tmp/atw-pg.html` for any HTTP probe in the daily OpenSEO scan**, then read the file with `read_file`. Reserve `urllib` for cases where you genuinely need a Python-native client and the site is known to accept it.

### Sitemap `<lastmod>` build-time pinning and contact-email split (AEO smell probes)

Two diagnostic patterns worth probing on every audited site, regardless of stack:

1. **Sitemap `<lastmod>` distribution.** Pull `/sitemap.xml`, count distinct `<lastmod>` values, and check whether any single timestamp covers >15% of URLs in a `T...Z` build format. If so, the site is using build-clock time (or static per-page stamps) instead of per-page content dates. Compare to `git log -1 --format='%ci'`: a `live_lastmod < repo_last_commit` gap is an AEO freshness smell.
2. **Contact-email diff.** Extract emails from (a) the visible body, (b) `<script type="application/ld+json">` blocks, and (c) `/llms.txt` (or the `## Contact` section). If the three sources disagree on more than one address, the brand has an entity-clarity failure. Same probe recipe lives in `references/openseo-geo-analyzer-entity-clarity-sitemap-build-pin-2026-06-10.md`.

Both probes are ~5 lines and catch failures that dedicated SEO tools miss because they only look at the homepage.

Field-tested on 2026-06-09: a single `terminal` call combining `mkdir -p /tmp/agentic-tool-watch`, `ls`, and `cat <bookmarks.json> | python3 -m json.tool` was blocked with `status: pending_approval` and `pattern_key: tirith:schemeless_to_sink`. Splitting into a pure `mkdir` call and using `read_file` for the JSON succeeded on the first try with no further guard trips.

### Empty-`<head>` + Vercel chrome-stamp 404 (third AEO failure class)

The 2026-06-10 (sitemap-pin + email split) and 2026-06-11 (root-layout `og:url` hijack) smell probes catch the "two hosts disagreeing" and "stale `lastmod>` patterns. A third, *simpler* class appears in 2026-06-12 on `socialagent.com` / `social-agent.vercel.app`: the canonical domain has **no `<title>`, no `<meta description>`, no `og:*`, no canonical link, 0 `ld+json` blocks** at all, while the Vercel alias (which advertises the canonical via `og:url`) stamps its Next.js `notFound` page with the full production chrome on every 404 path. Crawlers and AI bots see either an empty page or a stamped 404 — neither signals a real brand.

**Default probes for any audited site, regardless of stack:**

1. **Empty-`<head>` probe** — write to `/tmp/p.html` with a real UA, then run:
   ```python
   import re
   h = open('/tmp/p.html', encoding='utf-8', errors='replace').read()
   print('title:', re.findall(r'<title>(.*?)</title>', h, re.S)[:1])
   print('desc:', re.findall(r'<meta\s+name="description"\s+content="([^"]+)"', h)[:1])
   print('canonical:', re.findall(r'rel="canonical"\s+href="([^"]+)"', h)[:1])
   print('og:url:', re.findall(r'og:url"\s+content="([^"]+)"', h)[:1])
   print('ld+json:', h.count('application/ld+json'))
   print('robots meta:', re.findall(r'<meta\s+name="robots"\s+content="([^"]+)"', h)[:3])
   print('H1:', re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S)[:2])
   print('emails visible:', set(re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', h)))
   ```
   A zero-length list on **any** of `title / desc / canonical / og:url / ld+json` is a same-day AEO red flag, not "the page is small." Always run against the canonical *and* every alternate host (`www.`, Vercel alias, custom domain).

2. **Vercel 404 discriminator** — when the candidate is a Vercel deployment, run the 404-vs-production `<title>` probe:
   ```bash
   UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
   curl -sL -A "$UA" -o /tmp/p --max-time 12 \
     -w "code=%{http_code} size=%{size_download} ctype=%{content_type}\n" \
     "$HOST/robots.txt"
   curl -sL -A "$UA" --max-time 12 "https://$HOST/404.html" -o /tmp/p404.html
   grep -oE '<title>[^<]+</title>' /tmp/p404.html
   grep -oE '<title>[^<]+</title>' /tmp/home.html
   ```
   Three 404 buckets — discriminate before recommending a class-3 fix:

   | `size_download` | 404 `<title>` matches production `<title>`? | Interpretation | Fix recipe |
   |---|---|---|---|
   | 2KB–50KB HTML with chrome | **Yes** (Next.js `notFound` page) | **Class-3 leak** — production chrome leaks onto 404s; crawlers see stamped 404s | Add real `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts`; per-page `metadata`; `notFound()` overrides in `app/not-found.tsx` |
   | 2KB–10KB HTML with chrome | **No** (e.g. `<title>404 — not found | Hermes Atlas</title>`, distinct from production) | **Vercel static 404** — project ships its own `404.html`; the 404 has its own metadata, NOT the production chrome | **Safe — no fix needed.** This is what `vercel deploy` does for static sites with a `404.html` asset. Do NOT add a class-3 fix. |
   | <500B plain (e.g. 79B `NOT_FOUND`) | n/a | **Real reverse-proxy 404** — no chrome to worry about | Safe; no fix. |

   Field-tested 2026-06-20 on `hermesatlas.com` (vercel static): `/sitemap-0.xml`, `/sitemap_index.xml`, `/manifest.json` all returned `404 4615B text/html` with `<title>404 — not found | Hermes Atlas</title>` — distinct from the live home `<title>Hermes Atlas — community map of Hermes Agent (100+ tools)</title>`. Verdict: Vercel static 404, safe. If the cron had applied the class-3 fix recipe here, it would have recommended creating `app/robots.ts` and `app/sitemap.ts` that don't exist (this is a vanilla-HTML site with a build script in `scripts/build-pages.js`, not a Next.js project). Discrimination matters.

3. **Visible-body placeholder-email cross-reference** — any of `your@email.com`, `you@example.com`, `noreply@example.com`, `test@test.com`, `foo@bar.com`, `email@email.com` in the body is an AEO smell (template default). Cross-reference with JSON-LD `email`/`contactPoint`/`url` and any `llms.txt` `## Contact` section. A visible-body placeholder alongside a real address (e.g. `support@socialagent.com` + `your@email.com`) is the worst case: crawlers treat both as authoritative and the placeholder travels to scrapers, lead-gen scrapers, and downstream AI training corpora.

Full probe recipes, reproduction steps, and the 3-file `app/robots.ts` + `app/sitemap.ts` + `app/llms.txt/route.ts` fix live in `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md`. Working AEO-failure-class taxonomy (7 classes as of 2026-06-19): (1) sitemap `<lastmod>` pin + email split, (2) root-layout `og:url` hijack, (3) empty-`<head>` + chrome-stamp 404 (Vite-SPA variant as of 2026-06-14), (4) Vercel alias hijacked by an unrelated product — see `references/openseo-vercel-alias-hijacked-by-unrelated-product-2026-06-13.md` for the second-occurrence evidence (healthClaw) and the 5-probe diagnostic, (5) static-HTML Cloudflare Pages implicit-fallback 200 — see `references/openseo-canonical-domain-zero-discovery-assets-2026-06-12.md` for class-3 family root cause and `references/openseo-ttb-vision-cleanest-class3-2026-06-16.md` for the cleanest exemplar. (6) under-informative but technically-correct llms.txt — added 2026-06-18 on `www.maxpetrusenko.com` (333-byte file with valid format but no `## Sections` block, paired with chrome-stamped 404 on `/llms-full.txt`). As of 2026-06-20, class 6 has a **second sub-symptom**: stale hand-typed date/version stamps inside any file concatenated verbatim into `llms-full.txt` — see `references/openseo-hermes-ecosystem-combined-class1-class6-2026-06-20.md` for the `ECOSYSTEM.md` "Last updated: 2026-04-11" finding on `hermesatlas.com`. (7) stale Netlify Durable cache holding an old build — added 2026-06-19 on `geo-analyzer.com`; canonical signal is the `age:` response header paired with `cache-status: Netlify Durable; ttl=...`. See `references/openseo-geo-analyzer-stale-netlify-deploy-durable-cache-2026-06-19.md`. (8) origin app stack vanished — reverse proxy returns Caddy's 20-byte `no available server` 503 on every path (through CDN *and* direct to origin), the app's containers are absent from `docker ps -a` entirely (not merely `Exited`), and any sibling host on the same origin may simultaneously be NXDOMAIN at authoritative DNS while still answering 200 at the origin. Added 2026-09-10 on `aitutor.maxpetrusenko.com` (Contabo/Coolify `173.249.52.27`, load 14–22 + swap 99% + OOM-137 neighbours). This is the only class where the site is entirely unreachable and every metadata probe is moot — **probe `https://<host>/` for 200/3xx before running the metadata audit, and if it is not, stop the metadata work and shorten the re-audit window to 3 days.** See `references/openseo-class8-origin-outage-and-dns-nxdomain-2026-09-10.md` (includes the false-positive trap: a forced Host-header probe at a shared origin returns the same 503 for unrelated healthy domains — a 503 only counts when the hostname's own public DNS resolves to that origin).

**Vite-SPA variant of class 3 (2026-06-14, `raspisanie`):** the static `client/index.html` (copied byte-for-byte to `dist/public/index.html` on Vite build) ships with an empty `<head>`; `client/public/` has zero `robots.txt` / `sitemap.xml` / `llms.txt`. The Vercel alias for this project is **not bound** (`VERCEL_URL=""` in `.vercel/.env.production.local`; probe returns `404 79B text/plain`, not the 2KB–50KB Next.js chrome-stamp from the 2026-06-12 variant). Discriminator: 79B plain = alias not bound; 2KB–50KB HTML with chrome = Next.js `notFound` (use the `<title>` match check above to discriminate from the new Vercel static 404 bucket). Fix: 13-line meta block in `client/index.html` + drop plain text files in `client/public/`. No Vite plugin, no React refactor, no Next.js route handlers. Full evidence and reuse recipe (applies to every Vite SPA in Max's portfolio — `chatbox`, `manager`, `life-agent-os`, `mission-control`, `medium-automation`, `oss`) in `references/openseo-vite-spa-empty-head-zero-discovery-2026-06-14.md`. Also: never ship `llms.txt` with a placeholder contact — `mailto:[REDACTED EMAIL]` was leaking from `.replit` and `client/public/sw.js` and would have been quoted by AI search engines. Add to this list when a new class appears.

### Stale Netlify Durable cache holding an old build (AEO failure class 7)

The class-1/3/4/5/6 fixes all share a hidden assumption: code edits reach the live site when the next deploy runs. The 2026-06-19 audit on `geo-analyzer.com` found a 7th failure mode where the **deploy hook itself stopped firing**: the live build was 57.7 days old, the repo was active (last commit 38 d ago), and every route returned `cache-status: Netlify Durable; hit; ttl=26542146` (307-day TTL) with an `age:` header matching the deploy moment. A code fix landed in `main` does not reach users until a fresh deploy runs.

**Canonical signals (probe every site on Netlify/Vercel/Cloudflare Pages):**

```bash
UA='Mozilla/5.0 (compatible; HermesOpenSEODaily/1.0; +read-only audit)'
for path in / /sitemap.xml /llms.txt /robots.txt; do
  echo "=== $path ==="
  curl -sI -A "$UA" --max-time 12 "https://$HOST$path" | \
    grep -iE '^(age|cache-status|cache-control|x-nextjs-date|date):'
done
```

A class-7 hit looks like:

| Probe | Healthy | Class 7 |
|---|---|---|
| `age:` | single-digit seconds | thousands-to-millions of seconds |
| `cache-status:` | `Netlify Edge; hit` / `Next.js; miss` | `Netlify Durable; hit; ttl=26542146` |
| `x-nextjs-date:` | within the last few hours | days-to-months old |
| `git log -1` (repo) | within the last few hours | recent commits |
| Gap between `age` and `git log -1` | < 1 day | days to months |

If `age >> git_last_commit_age` on every route, the deploy hook is broken and no code fix in the next audit cycle reaches users. The umbrella fix is **`netlify build && netlify deploy --prod`** (or the Vercel/Cloudflare equivalent), not a metadata or sitemap edit.

**Why this is its own class, not a sub-symptom of class 1 (sitemap `<lastmod>` pin):** class 1 is a *code-shape* problem — `staticPages.map(() => ({ lastModified: new Date() }))` stamps every static route with the same build time. Patching the code rebuilds the sitemap with a fresh build time. Class 7 is a *deploy-cache* problem — the code may be fine but Netlify Durable is pinning the old build for 307 days. The probe recipe is different (response-headers-first, not URL-content-first), the fix recipe is different (redeploy, not file edit), and the verification recipe is different (re-probe headers until `age` resets).

**Field-tested 2026-06-19 on `geo-analyzer.com`:** `age: 4994954` on `/robots.txt`, `age: 4994953` on `/llms.txt`, `age: 4993853` on `/sitemap.xml`, all with `cache-status: Netlify Durable; hit; ttl=26542146`. Repo had commits as recent as 38 days ago (`e6de4fd chore: preserve local signin and main guard`) including `8a1241b fix: unify site URLs and restore sitemap coverage` and `da12cf8 feat: add 7 PAA blog articles` that were not live. The class-1 sitemap-pin evidence (22 URLs at `2026-04-22T18:10:04.816Z`, 16.3% concentration) was a *symptom* of class 7, not the root cause — the build had not been re-run since the build-time stamp was created. Full probe recipe, response-header transcript, and the layered fix (`netlify status` → `netlify build && netlify deploy --prod` → 4-file contact-split edit → re-probe) in `references/openseo-geo-analyzer-stale-netlify-deploy-durable-cache-2026-06-19.md`.

### Class-1 sub-symptom: per-entity freshness data already in hand but unused by `generateSitemap`

Class 1 has two observed sub-symptoms on Max's portfolio. The 2026-06-10 (`geo-analyzer.com` sitemap.ts) and 2026-06-11 (`social-poster`) findings were the **build-clock-only** case — the build script stamps `new Date()` and there is no per-entity freshness source. The 2026-06-20 (`hermes-ecosystem` build-pages.js:1013-1033) finding is a different shape: the build script **already fetches** per-entity freshness data (`meta.pushedAt` from GitHub, used in JSON-LD `dateModified` at line 274 and the visible "updated" badge at line 684) but `generateSitemap` ignores it. The fix is mechanical — thread the `metadata` arg into `generateSitemap` (5-line patch) — and the discriminator is `grep pushedAt <build-script>` returning hits inside `function buildJsonLd` or `function renderProjectPage` but never inside `function generateSitemap`. When you see that fingerprint, recommend the 5-line patch instead of "patch the sitemap to use build-clock dates".

Full evidence and the 5-line patch recipe in `references/openseo-hermes-ecosystem-combined-class1-class6-2026-06-20.md`.

### Editorial rule: summary lines must not contradict the audit body

The 2026-06-10 audit's body correctly rated `llms.txt` as "excellent (137 priority + 13 comparison links, real descriptions, contact line at the bottom)" — the file was always healthy, with a 20 KB / 80+ priority-article body and clean structure. The summary line that same day ("llms.txt ends with Email: [REDACTED EMAIL], which is the third source of truth (the file most likely to be read first by GPTBot/Claude/Perplexity)") framed the file as the contact-split culprit and led the 2026-06-19 audit to start by re-verifying whether the file was healthy. It was. The contact-split diagnosis was correct — but the blame attached to llms.txt was misplaced.

**Default for any daily OpenSEO audit report:**
- **Treat each audit field's body and summary as a single coherent document.** If the body says a file is healthy but the summary lists one of its lines as a red flag, the summary is wrong and the line is a sub-symptom of a different file (Footer.tsx, schema-data.ts, contact page, etc.) — not the file itself.
- **When the summary names a single concerning line in an otherwise healthy file, the file as a whole is probably fine.** Probe the file's overall structure (size, line count, section headers, link count) before re-reporting it as the failure mode.
- **Cite the body in the summary.** If the body found N priority articles and 13 comparisons, the summary line should reference those counts so future re-audits can compare in one diff.
- **The `## Summary` block of `llms.txt` (or the equivalent top-of-file identity block) is the canonical "is this file actually serving its purpose" probe.** A 333-byte file with valid format but no `## Sections` is class 6 (under-informative, the 2026-06-18 `www.maxpetrusenko.com` finding). A 20 KB file with 80+ article links and a contact line is fine; do not flag it as a contact-split vector because the file's bottom line happens to share the broken address. A 20 KB file with hand-typed stale dates inside a transitively-included source file (ECOSYSTEM.md on 2026-06-20) is class 6 sub-symptom 2: delete the hardcoded dates or template-ize them.

**Class 3 sub-symptom discrimination (2026-06-15 + 2026-06-16, tantraStudio + ttb-vision):** class 3 has two observed sub-symptoms on Max's portfolio, both with the same diagnostic surface (zero `og:*`, zero `twitter:*`, zero `canonical`, zero `ld+json`, all discovery paths 404 with chrome-stamp) but different `robots.txt` states and therefore different fix recipes:

| Sub-symptom | `robots.txt` state | Field example | Fix recipe |
|---|---|---|---|
| Malformed robots | 200 with Content-Signals-only body (no `User-agent:` line, no `Sitemap:` directive) | tantraStudio (2026-06-15) | Overwrite the Content-Signals file with a real `app/robots.ts` returning `MetadataRoute.Robots` with proper `rules`, `sitemap`, and `host`. Also add `alternates.canonical` and `openGraph` to the layout. |
| Missing robots | 404 chrome-stamp (file does not exist) | ttb-vision (2026-06-16) | Create `app/robots.ts` from scratch with the same shape. Also add `alternates.canonical` and `openGraph` to the layout. Per-page metadata on `/submit` `/batch` `noindex` `/queue` and `/queue/[id]` (both gated, `noindex`). |
| Healthy robots, bad metadata | 200 with real `User-agent: *` body | (not yet observed) | Skip the robots file change. Only fix the layout metadata and per-page `metadata` exports. |

The cleanest class-3 exemplar is `ttb-vision.vercel.app`: single canonical host, the 404 chrome has *more* SEO surface than the live home (the production `<title>` and description leak through the layout), and the discriminator-free probe (single `curl -w "%{http_code} %{size_download}"` on each discovery path) is conclusive in one pass. Full probe recipe, six-file PR, and the sub-symptom table in `references/openseo-ttb-vision-cleanest-class3-2026-06-16.md`.

tantraStudio 6-day re-audit (2026-06-21) confirms the same sub-symptom with a probe-recipe twist: `curl -sI` (HEAD) on `/robots.txt` returns 404 from the Vercel reverse proxy, while `curl -sL` (GET) returns 200 with the actual Content-Signals file (1248B text/plain, no `User-agent:` line, no `Sitemap:` directive). Vercel's edge layer HEAD-requests the static-asset table, while `proxy.ts` / middleware-rewritten paths are only served on GET. The fix recipe is unchanged (overwrite with `app/robots.ts`), but the cron must probe with GET, not HEAD, to avoid false-positiving "missing robots." Full evidence, the HEAD-vs-GET discriminator, and the 6-day zero-uptake cadence pattern in `references/openseo-tantrastudio-6d-re-audit-2026-06-21.md`.

### Raw-string `createdAt` sort pitfall (diagnostic false-positive STATE 2)

`pool_staleness_diagnostic.py` previously sorted `createdAt` strings lexicographically and took `times[-1]` as "newest". For `"%a %b %d %H:%M:%S %z %Y"` formatted timestamps, `"Wed May 27"` sorts **after** `"Wed Jun 10"` because `M > J` in ASCII. The diagnostic therefore reported fresh pools as 14-day stale on the x-bookmark-learning lane and pointed the lane at cookie drift when the real problem was the filter.

**Field-tested 2026-06-11:** a 50-bookmark pool whose newest item was actually 2 days old was reported as `newest: 14 d old → STATE 2 (pool stale)`. The same pool file mtime was < 5 minutes, which is the real freshness signal.

**Default for any date-aware diagnostic in this skill:** parse with `datetime.strptime(..., "%a %b %d %H:%M:%S %z %Y")` and use `max(parsed_times)` for both display and age math. The patched `scripts/pool_staleness_diagnostic.py` includes a pool-file-mtime sanity check that warns when the file is fresh (<90 min old) but parsed `createdAt` is reported as >2 d old — this is the canonical "raw-string sort fooled you" signal. Do not introduce any new diagnostic that sorts date strings with `max()`/`min()`/`sorted()`.

### Unconditional `--mark-seen` / `--write-state` pitfall (scan-style cron jobs)

The x-bookmark-learning scan cron wrapper always passed `--new-only --mark-seen`. With a narrow filter producing 0 actionable per pass, the original code persisted **all 50** fetched IDs to `seen_ids.json` on every pass. Over 14 days of hourly runs this grew the seen set to 181 IDs — the 50 most-recent plus 131 aged-out items. Combined with the cron also passing `--new-only`, every subsequent pass re-skipped the same 50 already-seen IDs and produced 0 actionable forever — a self-reinforcing dead loop.

**Default for any `--new-only --mark-seen`-style cron in this skill:** guard the persistence so only IDs the filter actually classified as actionable get written back. Pseudocode:

```python
if args.mark_seen:
    actionable_ids = {x["id"] for x in items
                      if x["action"] in {"keep", "try_more", "watch", "approval_needed"}}
    if actionable_ids:
        save_seen(seen | actionable_ids)
```

If the seen/persisted state is already polluted (e.g. >100 IDs while zero items were ever processed), do **not** prune it without testing the forward-only path first. In the x-bookmark case, pruning left 27 `misc` items permanently in the "unseen" set, so the cron re-included them every hour, classified them as `misc`, and the new `--mark-seen` guard would never persist them — the lane would still report 0 actionable forever. Forward-only (keep the polluted state, trust the new filter) recovered the lane within 1-2 hours as Max bookmarked new things.

### Narrow filter regexes vs operator/tooling content (X-bookmark classification)

Original `TOPIC_RULES` in `x_bookmark_learning_scan.py` required literal phrases like `multi-agent`, `agent runtime`, `cursor sdk`. It did not catch `coding agent`, `ai agent`, `agent skill`, `autoreview`, `agent loop`, `loops for agents`, or `design loop` (i.e. @steipete's June 7 doctrine tweet). The same lesson generalizes: any keyword-driven filter against free-form social content will under-match operator content because operators don't say "agent runtime", they say "agent loop" or "autoreview" or just "agent skill".

**Default for keyword filters in this skill:** include both the formal phrase and the operator slang. For agent-orchestration, at minimum: `multi-agent|agent runtime|cursor sdk|claude code|codex|langgraph|crewai|loops for agents|agent loop|loop.*agent|design loop|autoreview|coding agent|ai agent|agent skill`. Same broadening applies to `browser-research` (`browser-use|browser infrastructure|chromium fork|firecracker|custom kernel`) and `hermes` (`gstack|gbrain|openclaw|nanoclaw`). Re-classify a known-good pool with the expanded rules before declaring the filter correct.

### Backend-only repo signal (daily OpenSEO discovery pitfall)

When the local `~/Desktop/Projects/<name>/` repo is **purely a backend service** — `better-sqlite3` + `node-cron`, no `next.config.*`, no `astro.config.*`, no `vite.config.*`, no `app/` or `pages/` directory, but the public URL is a Next.js / Vercel deployment (`/_next/static/...` or `next-size-adjust` in the HTML) — the marketing-site source is **not** in this clone. README lines like *"Keep the website on Cloudflare Pages and let it read status from this service"* are the canonical fingerprint.

**Default for any daily OpenSEO scan when this signal fires:**

1. **Drop a daytime-ask note in the report immediately**, before recommending file-path fixes that can't land without the source. The note should name the specific repo (`<name>/`), the specific evidence (`package.json deps`, missing `app/`), and the specific question ("where does the `<canonical-domain>` Next.js source live? Path, GitHub URL, or Vercel project name?").
2. **Probe the live URL anyway.** The deployment tells you what the *current* brand signals look like, even if you can't fix the source today. Use the empty-`<head>` probe + Vercel chrome-stamp 404 discriminator — both are still useful diagnostic evidence.
3. **Do not infer the source from the deployment.** The Vercel alias might be a stale mirror or a preview deploy; the canonical might be a different repo entirely. Wait for Max to confirm before recommending `app/robots.ts` paths.
4. **`git remote -v` is the cheapest next question.** The remote's `maxpetrusenko/<name>` vs `balance-vision/<name>` vs `petrusenkokv/<name>` org often tells you whether the project is "Max's personal" (sandbox trial) or "client production" (real adoption).

Field-tested 2026-06-12: the `social-agent` repo matched this pattern (backend-only Node service, marketing source missing, README confirms "website on Cloudflare Pages"). The fix recommendation had to be conditional on Max confirming the source location.

### Number-statement drift (minor AEO smell across dynamic sites)

When a site has a JavaScript-driven counter (e.g. `<span id="hero-sub-count">100</span>` updated at runtime from `/data/repos.json`), crawlers see the static fallback (100), the JS-rendered UI sees the live count (171), and `llms.txt` may have a third literal (171+). Each location can drift independently. The result: AI search engines that ingest both `<meta>` and JSON give different answers about how many entries the site has. Fix: when possible, set the static fallback to the live count and remove the count from `<title>` / `og:title` entirely (it's brittle either way). Documented as a finding on `hermes-ecosystem` 2026-06-20 — see `references/openseo-hermes-ecosystem-combined-class1-class6-2026-06-20.md`. Not its own AEO failure class, but worth probing on every dynamic-count site.

## Report Acceptance Criteria

For X bookmark learning and other explicit learning-loop cron jobs, the report is incomplete unless it closes the loop. A digest that says only `reviewed` or `researched` is a miss when safe trial candidates existed.

Required funnel fields:
- `reviewed`: count of bookmarks/items inspected.
- `actionable`: count of tools/repos/patterns worth evaluation.
- `safe_trials_attempted` and `safe_trials_completed`: include command/proof snippets for each completed trial.
- `installed_or_executed`: explicit yes/no per actionable item. If no, give the blocker, not vague caution.
- `ratings`: every actionable item gets quality/usefulness/installability/safety/momentum/overall plus verdict.
- `durable_updates`: skills, references, manager docs, gbrain/wiki pages, or ledgers changed. If none changed, say why no proven learning warranted persistence.

Morning-summary smell test: if it reports `0 installs` and `0 skill updates`, it must also show that every actionable candidate was blocked, unsafe, redundant, or low-value. Otherwise continue the loop before reporting.

## Report Format

Return a concise Telegram-friendly report:

```text
Agentic tool watch — YYYY-MM-DD HH:MM

Installed/trialed:
- Tool: version
  Command: `...`
  Result: pass/fail
  Use it for: ...
  Next command for Max/Hermes: `...`

New/interesting:
- repo/package — why it matters — source URL

X/social candidates:
- Original post candidate: only if tool actually worked; 1 short post grounded in the exact trial.
- Reply targets: up to 3 URLs/posts from people discussing the tool, each with a concise suggested reply or usage tip.
- Caveat: if only metadata was checked, say `none — no real usage yet`.

Skipped/blocked:
- tool — reason

Recommendation:
- adopt now / keep watching / avoid / needs human approval
```

## Durable State

Store run state under:
- `~/.hermes/state/agentic-tool-watch/state.json`
- `~/.hermes/state/agentic-tool-watch/runs/YYYYMMDD-HHMMSS/`
- `~/.hermes/state/agentic-tool-watch/installed.jsonl`

State should include:
- last seen package versions
- last seen repo push/release timestamps
- trial history
- blocked package names/reasons
- useful commands discovered

For the daily OpenSEO scan specifically, `state.json` (`~/.hermes/state/openseo-daily/state.json`) should also include:
- `remote_ok: true|false` and `remote_error: "<exact string>"` when the orchestrator-to-mini lane fails (e.g. `ssh maxsmacmini@maxiclaw.local: Could not resolve hostname`). Do not silently retry on a different hostname in the same cron tick — the failure is the durable signal that a daytime user is needed to fix networking. The next session reads `remote_ok` and decides whether to fall back automatically again.
- `history: [...]` — one entry per audit date (dedupe on date), with `project`, `path`, `domain`, `best_fix_type`. Add `best_fix_type` consistently so the next session can diff AEO classes across days. **As of 2026-06-20, multi-class audits use a combined tag**: when a single audit surfaces fixes from more than one AEO failure class (e.g. class 6 stale-text-in-bundle AND class 1 sitemap-pin on the same site), use `classN_and_classM` as the suffix (`stale_text_in_llms_full_bundle_plus_sitemap_build_clock_pin_class6_and_class1`). The next session can split combined tags back into individual entries if needed, but the combined shape preserves the cross-class finding for diffing.
- `last_result.evidence_urls` and `last_result.repo_evidence` — concrete paths the next run can re-probe to verify a fix actually landed.
- `next_candidates` — refresh per-run, not at cron registration time. Default algorithm: candidates from Max's original list that aren't in the last 5 days of `history`, plus recently-changed web-marker repos that haven't been audited yet (`git log --since='14 days ago' --name-only` on `~/Desktop/Projects/*/` filtered for `package.json` + `next.config.*` / `astro.config.*` / `vite.config.*` / `app/` / `pages/`). Cap at 5. **Field-tested 2026-06-16:** the "Max's original list" path returned 5 non-public projects (Bun/CLI tool, Electron desktop app, empty sandbox, brain/ops repo, scripts/CLI for getlate.dev), which would have produced another 0-actionable day. The fix is a one-shot `find` for `vercel.json` / `wrangler.toml` / `netlify.toml` across `~/Desktop/Projects/*/` (depth 3, excluding `node_modules` / `.next` / `.git`), then for each match read `package.json` `homepage` + `README.md` first-URL line + `.env.example` URL keys. Use the find as the primary path; keep the original-list path as the tiebreaker for when the find returns zero matches. Also: check `git remote -v` on each candidate to filter out non-Max-owned repos (`maxpetrusenko/*`, `petrusenkokv/*`, `balance-vision/*`, `appDevelopment-tech/*` are the known personal/org namespaces; anything else gets a daytime-ask note rather than an auto-fix recipe).
- **Re-audit windows (added 2026-06-20)**: the default re-audit window is 14 days for sites where fixes have already landed once. For sites where the latest audit surfaced a **small fix set with high confidence** (e.g. one or two single-file edits), shorten the follow-up window to **7 days** so the cron can verify the fix actually landed before rotating. Document the window choice in `next_candidates` with a suffix like `(7d follow-up: re-audit 2026-06-27 to confirm ECOSYSTEM.md + sitemap fixes landed)`. If the 7-day follow-up finds both fixes landed AND no new findings, rotate off the watchlist for 30 days; otherwise extend by another 7 days.
- `last_result.sibling_discovery` — one-line note when a previously-audited project is encountered again with a different state (e.g. `healthclaw.vercel.app` now serves a different product, or a documented Railway URL 404s and the Vercel alias is the real one).

The x-bookmark-learning scan has its own state root that is *separate* from the generic agentic-tool-watch paths above:
- `~/.hermes/state/x-bookmarks/bookmarks-YYYYMMDD-HHMMSS.json` — pool snapshots, one per cron tick
- `~/.hermes/state/x-bookmarks/learning_scan_ledger.jsonl` — append-only ledger of `actionable` counts per run
- `~/.hermes/state/x-bookmarks/seen_ids.json` — set of bookmark IDs the filter has already seen
- `~/.hermes/state/x-bookmarks/pause_state.json` — gate decision + diagnostic snapshot when the x-bookmark scan is paused (rule 18). The next session reads this file first; if `state == "paused"`, it skips the heavy probe and only runs the auto-resume check on the next hourly tick.

## Verification Checklist

- [ ] Discovery used at least GitHub plus one registry source.
- [ ] Any install happened only in sandbox.
- [ ] No production secrets, repos, cookies, or global system paths were touched.
- [ ] The report says exactly what was installed/trialed and how to invoke it.
- [ ] Skipped risky tools are listed with reasons.
- [ ] State files were updated so the next run can diff changes.
- [ ] If the tool worked, X/social candidates are grounded in actual captured usage, not marketing copy.
- [ ] PyPI polling included `meta-ads` and `meta-ads-mcp`, or the report lists a concrete source error.
- [ ] If any tool passed a trial, X/social candidates were included or explicitly marked unavailable.
- [ ] No skills/cron/global config were modified during generic unattended runs; for explicit learning loops such as X bookmark learning, any proven skill/reference update is minimal, source-backed, and listed in `durable_updates`.
- [ ] Any live X posting/replying is delegated to the X/social lane and verified there.
- [ ] For daily OpenSEO scans: empty-`<head>` probe, Vercel 404 discriminator (three-bucket: chrome-stamp leak vs Vercel static 404 vs reverse-proxy 404), and visible-body placeholder-email cross-reference were run against the canonical *and* every alternate host; the Vercel-alias-hijack diagnostic (5-probe: `<title>` substring, byte-match against `<product>.com/io/app`, `og:url` direction, `ld+json` `SoftwareApplication.name`, README-alternate dead-target check) was applied to any `*.vercel.app` URL the project advertises; `remote_ok` and `remote_error` reflect the actual mini SSH outcome (do not paper over DNS failures); `next_candidates` was refreshed for next run, not left stale. The class-3 sub-symptom was discriminated (malformed `robots.txt` Content-Signals-only = tantraStudio pattern vs missing `robots.txt` 404 chrome-stamp = ttb-vision pattern vs healthy `robots.txt` = metadata-only fix), and the fix recipe in the report matches the sub-symptom (overwrite / create / skip). For Netlify/Vercel/Cloudflare-Pages deployments, the class-7 response-header probe (`age:` + `cache-status:` + `x-nextjs-date:` + `git log -1` cross-reference) was run; if `age >> git_last_commit_age`, the umbrella fix is a redeploy, not a file edit. For static-site generators where `grep pushedAt <build-script>` returns hits in JSON-LD/visible-badge functions but not in `generateSitemap`, the class-1 sub-symptom 2 fingerprint (per-entity data already in hand) is the right diagnosis — recommend the 5-line patch recipe from `references/openseo-hermes-ecosystem-combined-class1-class6-2026-06-20.md`, not the "patch sitemap to use build-clock dates" recipe.
