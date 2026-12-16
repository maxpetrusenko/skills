---
name: linkedin-hiring-posts-lane-ops
description: Use when running the LinkedIn hiring-posts cron lane.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linkedin, cron, hiring, comments, worker-2]
    related_skills: [linkedin-dm-lane-ops, linkedin-own-post-replies-lane-ops]
---

# LinkedIn Hiring-Posts Lane (worker-2)

## When to Use
- Running the daily hiring-posts cron lane (worker-2) on the mini.
- Debugging or extending the w2 discovery/comment pipeline in `linkedin-daily-runs/<date>/`.

Daily cron lane: find fresh hiring posts, research pay, leave public comments (cap 20/day), Easy Apply only for <=24h postings with good pay. Runs against the real Chrome clone `chrome-work` at CDP port 9334 (agent-browser session `li-p3`) on the Mac mini. NEVER cookie-inject or read ~/.linkedin-mcp; never use Social Poster. `maxpetrusenkoagent-mini` is logged out — don't use it.

## Working dir
`~/.hermes/scripts/state/job-ops/state/linkedin-daily-runs/<YYYY-MM-DD>/` holds per-day scripts + state. Copy the previous day's scripts forward and patch rather than rewriting.

## Current search-only safety contract

Use the current run prompt over the historical pipeline below. When it restricts LinkedIn to three search pages, load each exact query once in an owned tab. Never open post permalinks, profiles, company pages, LinkedIn jobs, feed, identity checks, or reload. Current lane cap is 10 comments/day. Verify comments from a fresh DOM read on the same search page after 5 seconds. Historical scripts that navigate posts or reload are incompatible and must not run.

Keep the run prompt's remaining-comment allowance as an independent ceiling. `plan` and `record` can report different remaining caps in the same run; a larger helper result never authorizes extra comments.

Audit direct-employer `AI & ML Ops Engineer` and `Cloud & AI Deployment Engineer` posts even when the helper labels them `role_not_target`; ampersand and deployment wording can evade its target-role regex. Check the actual linked title in saved card text before accepting a generic Software or ML Engineer pick, since Staff titles can survive the matcher. Do not assume search-card counts stay fixed while composing comments; re-count before another scroll and stop as soon as the loaded batch is about 40 cards.

Treat `plan` as candidate generation, not proof of an employer opening. Isolate the hiring ask in the post body from author headlines, shared material and reaction controls. Role matching across full cards can select an AI explainer or a non-engineering Director vacancy. Draft detail extraction can mistake reaction text for React; use only stack or domain details actually stated in the post. Never repeat the helper's blanket claim of eight years in TypeScript; the verified figures are Node 8, Python 8, TypeScript 5, eight total.

Reject financial-advice posts that merely mention companies hiring, Wellington/Kiwibank and Canberra roles outside the US, recruiter ads for unnamed clients, and technical-recruiter vacancies whose requirement lists contain engineering titles. These all pass the helper in some layouts. Read the actual hiring ask and employer, rather than trusting extracted titles.

Manually review all helper candidates before commenting. `junior_post` misses `early-career` and experience requirements beyond its first 500 characters, and the non-US location list misses Islamabad. A post advertising Islamabad and 0-2 years is ineligible even if `plan` selects it. Mixed-role posts need link-to-role matching: the route helper ranks ATS providers and picks the first link, which can be a manager role while the eligible Senior SWE link appears second. Select the correct external link explicitly and dedupe that exact job. In mixed-country posts, validate the title behind the US-specific link before treating the post as a US engineering opening. A ServiceNow Applied AI post advertised engineers and TPMs across the US, London and Dublin, but its US destination was Technical Program Manager. International engineer links do not establish an eligible US role. SurrealDB careers uses Pinpoint; inspect the actual posting JSON-LD for date and the description for US eligibility and engagement terms. Its general worldwide hiring language can coexist with a specific three-month contract that requires in-depth SurrealDB knowledge.

Check the external role title before treating a post's shorthand as an engineering vacancy. BlueAlpha's `FDE, Product` links to a Forward Deployed Product Manager role; keep the comment's stated interest distinct from application eligibility. A short-link interstitial can expose a Taiwan job-board destination such as 104.com.tw without navigating there; record the actual outbound URL and skip a non-US or unapproved board route.

Separate comment eligibility from application eligibility in delegated audits. A post with no location or no pay is allowed for comments under the current lane contract; do not hold a direct-employer remote opening merely because its country scope is unspecified. Enforce confirmed US location, publication age and compensation gates separately before applying. Parent must read the actual wording of every audit hold before closing the owned query tab, since the one-load contract prevents recovery after closure.

Before closing each owned search tab, audit the saved cards for direct-employer false negatives as well as helper picks. Mixed-role posts can inherit `senior_title` from a separate Head role, and `(& hiring)` can miss the hiring regex. Keep the first-300-character hiring-intent gate: a company post whose hiring ask appears only near the end still fails it. Audit before tab closure because the one-load search contract forbids reopening a query to recover missed candidates.

When three rejected candidates fill `plan --n 3`, later eligible cards appear as `cap_or_batch_full`. Review those saved cards offline before declaring the query exhausted; the batch limit is not a fit rejection. Stop scrolling when the first loaded batch reaches about 40 cards, even if that batch overshoots 40.

For `notion-publish`, use the exact project title `Job Ops`. If its keychain auth fails but JobOps API access works, pass `NOTION_API_TOKEN=jobops_dashboard_refresh.env_key()` only in a subprocess environment. Never print credentials. `NOTION_KEYRING=0` alone supplies no token. Read back the exact published page before claiming success.

## Historical pipeline (not search-only compatible)
1. **Discover** — `w2_discover.py`: Playwright `connect_over_cdp('http://127.0.0.1:9334')`, own tab via `get_work_page` (tracked in `w2-tab.json`); ~8 hiring queries sorted by date, past-24h; incremental JSONL; sanitize lone surrogates on write (`json.dumps(..., ensure_ascii=False).encode('utf-8','replace')`).
2. **Link resolution** — `w2_linkfetch.py`: past-week search per target, scroll, three-dot menu -> "Copy link to post" -> clipboard -> `https://lnkd.in/p/<id>` resolved via curl; saves `w2-links.json` incrementally (rerun-safe).
3. **Comment engine** — `w2_comment.py`: rerun-safe (skips `verified`); per target: goto post -> STOP check -> duplicate guard -> click `button[aria-label="Comment"]` -> editor `[aria-label="Text editor for creating comment"]` (both verified on the live build) -> type (delay 14ms) -> mark submit via `[data-w2-submit]` -> click -> verify by FRESH reload + expand comments -> `find_text_once`. Statuses: verified / submitted_unverified / verify_failed / error / skipped.
4. **Independent re-verify** — `w2_reverify.py` re-checks a sample of verified comments on fresh loads before reporting.
5. **Finalize** — `w2_finalize.py`: proof `<run_id>-hiring-posts-worker2.json|.md`; update `queue-status.json` `lanes.linkedin_hiring_posts`; `scripts/state/linkedin-hiring-targets.json`; append to job-ops `outreach-dashboard.md` + `daily/<date>.md` + warm-referrals `daily/<date>.md`; write `w2-jobops-routes-<date>.json` (routed leads).

## Pitfalls
- **`ab-lane ... click` needs the `@` prefix and refs still go stale between separate ab-lane invocations (each call re-selects the tab and renumbers). Working pattern that posted successfully 2026-11-10: `eval` a short JS that finds the post card by author text, sets `id="li-target-btn"` on its `button[aria-label="Comment"]`, then `scrollintoview` + `click "#li-target-btn"` by CSS selector; the composer then reports `editor: true`. Fill with `fill '[aria-label="Text editor for creating comment"]' "$TEXT"`, tag the composer's submit button (first button after the editor whose innerText is exactly `Comment`) with `id="li-submit-btn"`, then `click "#li-submit-btn"`. A bare `b.click()` from eval is NOT enough, it reports success without opening the composer. Verify from a fresh dump as usual.
- **`plan` also passes part-time hourly contractor reqs whose real bar is another discipline.** 2026-10-26: the only pick was Scopic's "Forward Deployed Engineer - AI Security & Compliance", remote and Python-flavored, but the ATS text showed a part-time hourly independent contractor role whose core requirement was hands-on cybersecurity compliance (NIST CSF/800-53, ISO 27001, SOC 2, FedRAMP, CMMC, PCI-DSS, CISO/GRC delivery) with no rate published. The comment was fine and verified; the apply was not. Read the external ATS text before submitting and skip when the title hides a different specialty or the engagement is hourly part-time.
- **`plan` can invent a detail the post never says.** 2026-10-25: the draft for a Mercor contractor ad claimed "fintech" while the card said "AI research lab, open source". Always re-read the card text (`componentkey="update-card-focus"` split, strip tags) and rewrite any unsupported noun before the lint/post step. A draft that names a domain is a claim, not boilerplate.
- **`plan` passes paid recruiter ads and agency-partner asks.** It picked a Mercor $120/hr 1099 ad, an ``NXT Eng`` placement-slate ad, an agency-onboarding post, and staffing-vendor reposts (Wise Skulls Bellevue onsite with no pay, UMATR NY repost). Skip whenever the poster is a placement/staffing account, the text asks agencies or founders to get in touch, or the role has no employer, no stack and no pay. The lane's value is a comment on a real employer req.
- **Sunday searches are mostly spam.** A 3-query run can legitimately return zero qualifying posts (84 cards on 2026-10-25, all recruiter/aggregator). Report zero honestly with per-card reasons; do not lower the bar to manufacture a comment on a dead application.
- **Weekday volume is as spammy as Sunday.** 2026-10-26 (Monday) produced 138 cards across the three queries and exactly one real employer req; the rest were staffing vendor blasts (one vendor reposted into all three searches), C2C bodyshop recruiters, non-US job boards and commentary posts. Report the zero honestly per query with the cards count and skip reasons; a one-comment day is the normal shape, not a failure.
- **Group posts** (`/feed/update/urn:li:groupPost:...`): comment composer is not actionable unless the account is a group member (a "Join <group>" button shows). Skip after one check; don't burn attempts.
- **Concurrent lanes**: apply lanes (waas ~11:30, ats ~12:30) share chrome-work. Work in your OWN tab; never `bring_to_front`; background-tab clicks/typing via Playwright work fine; don't steal the active tab.
- **Scroll robustness**: prefer `mouse.wheel` then fallback `window.scrollBy` if `scrollY` didn't move (background tabs can ignore wheel).
- **Selectors drift**: verify `[aria-label="Text editor for creating comment"]` and `button[aria-label="Comment"]` with a read-only probe on a live post page before a big run; keep the probe read-only (click trigger, Escape, never type).
- `stop_or_risk` gates: STOP file `linkedin-lane.STOP` + risk regex (captcha/checkpoint/rate-limit). Respect and record any halt; stop the run.
- Public comments stay plain — NO contact info in comments. Contact info (max.petrusenko@gmail.com / 786-543-6688) only in DMs.
- Wrap page evaluations in retry (`Execution context was destroyed` happens on SPA reloads); wait ~6-9s after goto before clicking.
- Engine pacing: ~40-60s per target (goto + type + verify reload). A 12-target batch ≈ 4-5 min. Run as background process with a log file and poll.

## Composer readiness and closure checks

Before filling an opened inline composer, check its card for an existing Max comment and cross-check the exact key against both hiring and comments ledgers. A manually recovered helper false negative can already have a verified comment. If one exists, leave the blank composer unfilled, record only the read-only duplicate finding in run proof, and do not duplicate a comment or ledger row.

Distinguish unfilled composer failures from submitted-but-unverified comments in run proof and daily totals. The record helper treats two consecutive verified:false rows as comment_failed even when no editor rendered and no submit was clicked; preserve its safety blocker, but correct the generated Notion card's generic login/delete-ledger advice when page checks show no authentication failure. Never delete hiring.jsonl or clear a blocker without Max's approval.

After clicking a card's Comment control, wait for the scoped editor to exist before filling. A successful click can precede editor rendering by several seconds. If fill finds no editor, do not attempt submit or classify it as a rejected LinkedIn comment. Check the same card once more without navigation. Record an unsuccessful attempt truthfully as unfilled and unsubmitted; only set verified true after a fresh post-submit DOM read. Never chain record --verified true unconditionally after verify.

Before closing a search tab, isolate every advertised role in mixed-role employer posts. A Principal vacancy does not disqualify a separate AI Senior Engineer vacancy in the same post. Complete this audit while the owned tab is still open; a later audit can document a miss but cannot authorize reopening the query.

## Saved-evidence-only finalization

When asked to finalize a completed run locally, do not execute an old dated finalizer or reopen searches. Read every saved cards/plan pair, group by the saved query URL, dedupe by exact card key, and distinguish closure-page appearances from repeated snapshots and cross-query unique keys. Saved raw DOM JSON may be JSON-encoded twice; decode a second time only when the first result is a string. Report final-plan helper labels separately from unique manually reconciled outcomes, and audit every ever-picked or `cap_or_batch_full` card across all snapshots. Restricted commenting and unresolved employer/location are not proven fit rejections. Assert the exact existing comment and lead records without appending duplicate ledger writes. Preserve prior runs and unrelated lanes, append daily history, and mark current Notion publication pending when publication belongs to the parent.

## State surfaces (all must be updated each run)
- `~/.hermes/scripts/queue-status.json` -> `lanes.linkedin_hiring_posts`
- `~/.hermes/scripts/state/linkedin-hiring-targets.json` (includes `warm_referrals_snapshot`)
- job-ops `outreach-dashboard.md`, `daily/<date>.md`, `state/linkedin-daily-runs/<date>/` proof JSON/MD
- warm-referrals `~/.hermes/state/warm-referrals/daily/<date>.md` (append a section)
