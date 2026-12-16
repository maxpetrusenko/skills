---
name: linkedin-own-post-replies-lane-ops
description: Use when running the LinkedIn own-post-replies cron lane.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linkedin, cron, lane, comments, replies, social]
    related_skills: [linkedin-dm-lane-ops, remote-browser-cdp]
---

# LinkedIn own-post-replies lane (worker-1-comments) — ops

## When to Use
- Running the daily `linkedin-own-post-replies-daily` cron lane (worker-1-comments): replying to comments on Max's own LinkedIn posts.
- Reading/debugging own-post comment state, refreshing `linkedin-own-post-targets.json`, or verifying prior replies.

Daily cron lane on the mini: reply to comments on Max's OWN LinkedIn posts. Caps: max 20 auto-approved replies/day, max 1 reply per parent comment. Public replies stay simple and plain — NEVER put phone/email in public comments (DMs only). No adversarial replies, no pile-ons, no family/private details. Stay in lane (no hiring/DM work). Never use Social Poster for LinkedIn.

## Session & auth
- Every browser command must use `~/.agent-fleet/bin/ab-lane linkedin-own-post-replies <cmd>`. The wrapper owns and reselects the lane tab on Chrome CDP 9334. Never call agent-browser directly, supply session/CDP flags, launch Chrome, use session subcommands, or connect Playwright to select arbitrary tabs.
- Never touch Instagram or another lane's tabs. Close the lane tab with `ab-lane linkedin-own-post-replies close` on completion or stop.
- Scoped interactive snapshot refs can expire across wrapper calls. If that occurs, re-identify the exact unique DOM control and use a narrowly scoped eval click; never infer success from the stale ref.
- Eval output can be double-encoded JSON; decode until it is an object, with a bounded maximum of three passes.
- Identity gate: `linkedin.com/in/me/` must resolve to max-petrusenko-40574b4a; abort + write blocker on captcha / checkpoint / "unusual activity" / authwall. Check the STOP file `~/.hermes/scripts/state/linkedin-lane.STOP` before every submit (and the reply script re-checks it pre-click).
- Never inject cookies; the `~/.linkedin-mcp` fallback files are dead. Never print cookie/token values.

## State & proofs
- Targets: `state/job-ops/state/linkedin-own-post-targets.json` — merge-refresh as a fresh-first union, don't clobber older entries.
- Proofs: `state/job-ops/state/linkedin-daily-runs/<date>/`. Preflight writes `<run_id>-own-post-replies.json/md`. Worker writes `w1-*` files, ledger `w1-replies.jsonl`, `w1-replies-last.json`, and worker proof `<run_id>-own-post-replies-worker1.json/md` (include: post URL, parent comment URN, commenter, classification, reply text, reply URN, fresh-read verification).

## Post discovery (activity page)
- `https://www.linkedin.com/in/max-petrusenko-40574b4a/recent-activity/all/`, wait ~8s, scroll 10–12 × `wheel(0,1700)` @ ~1.2s.
- **Cards link via `a[href*="/analytics/post-summary/urn:li:activity:"]`** — a `/feed/update/` href selector finds NOTHING (classic trap; cost a whole discovery pass once). ~20 newest cards; dedupe by activity id.
- **Card counts: use aria labels, never positional numbers.** Isolate a card by climbing from its analytics link until the parent has >1 analytics link, then read each `button`: `aria-label` starting `Reaction button state` = reactions, exactly `Comment` = comments, exactly `Repost` = reposts; the count is the button's innerText (strip zero-width chars), blank = 0. A positional read of the bar text is WRONG: the numbers attach to their own controls, so `3 ​ 1 ​ 689 impressions` is 3 reactions + 1 REPOST + 0 comments, not 1 comment. That misparse marked 4 posts `thread_read_unverified` across two runs; the aria scan resolved all four to zero external comments.
- `recent-activity/all` caps at 20 cards even after deep scroll; `Show more` there is the post-text expander, not pagination. Do not claim older-post coverage from this page.

## Authoritative comment detection (use this, not text heuristics)
- Own posts render their **post body in a `replaceableComment_` container too** (key `urn:li:comment:(activity:<postId>,<x>)`, text ends with "N impressions", starts `Max Petrusenko … Author`). Bare container counts therefore over-report.
- Reliable test: a container is a real comment iff it contains `[aria-label*="more options for"][aria-label*="comment"]`; the author is the regex group of `more options for (.+?)['’]s comment`. Max-authored containers = `^Max Petrusenko$`.
- Do **not** filter containers by the word `impressions` — Max's own replies carry impressions counts too ("73 impressions") and get silently dropped, producing false `n=0` across the board. That mistake cost a full false-negative scan pass.
- Reaction/comment counts in the activity-page card text are unreliable for gating (single number = reactions; comments only appear as a second number); read the post page instead.

## Reading comments
- **Permalink fallback:** `/feed/update/urn:li:activity:<id>/` can render only the page shell (≈2.1k chars, post body present, 0 `replaceableComment_` containers, 0 `button[aria-label="Reply"]`, no "View N comments" link) on consecutive runs. When that happens, do not conclude 0 comments — go back to the activity card, click its `button[aria-label="Comment"]`, wait ~3.5s, and read the card innerText after `Add a comment`: real comments mount inline (screenshot confirms). An empty `[role="dialog"]` is a shell, not the thread.
- The voyager read `GET /voyager/api/feed/comments?q=comments&updateUrn=...` returns 400; don't spend time on it.
- Post page: `https://www.linkedin.com/feed/update/urn:li:activity:<id>/`; wait ~7–9s; loop: click expanders → extract → `wheel(0,900)` @ ~1.8s; stop after ~4 rounds with no new mounts (busy posts need 20+ rounds; quiet posts read 0 containers in ~4 rounds).
- Containers: elements with `componentkey` starting `replaceableComment_urn:li:comment:` (query all `*` + getAttribute — the key sits on unclassed wrappers). Nested duplicates carry `CommentComponentReference_urn:li:comment:`; their innerText head shows the author.
- Comment URN = the trailing number of the container ck (`...,7511...)`).
- Replies (incl. Max's) render as SEPARATE containers with their own comment ids; a "Max Petrusenko ... Author" container adjacent to a parent = already replied.
- Expanders ("See previous replies", "Load more comments") are sometimes DIVs, not buttons — match across `div,button,a,[role=button]` by normalized exact text.
- **Cheap thread read (works when componentkey walk is flaky):** collect `button` elements whose `aria-label` or text matches `^Reply$` (their `innerText` is EMPTY — aria-label only), then climb ≤9 ancestors to the largest node with innerText > 25 chars. Each hit yields author + headline + relative time + comment text in one string, no page dump. Count of hits = number of comments/replies rendered, so `0` hits is a valid negative only after confirming the post itself rendered (body text contains the post body).

## Replying (one per parent, max 20/day)
- Find the container by a unique substring; require: no Max reply in the thread + visible `button[aria-label="Reply"]`. Click the trigger, then locate the editor inside that comment's reply composer. Never choose a global LAST `[role="textbox"]`: floating LinkedIn messaging panes can come later in the DOM, so this fills an unsent DM while Reply submits only the prefilled mention. Require the editor and submit button to share the verified parent-comment composer; type with real keyboard events, assert both composer text and parent identity, and click once. If a fresh reload reveals a mention-only reply, delete that exact new comment and fresh-read verify its absence; clear only an exact matching unsent draft, never unrelated DM text. Do not auto-resubmit the failed reply.
- **Verify with a fresh read**: reload the post, search `document.body.innerText` for the exact reply text; the reply shows as its own container with a NEW comment id. Record the reply URN. If not verified: mark `verified:false`, do NOT auto-resubmit (no double-post retries).
- The reply editor pre-fills the parent author's mention chip — do NOT repeat the name in your typed text (else it renders "Name Thanks Name"). The chip can omit credentials such as `, PhD` or use a different display-name form. Inspect the exact chip, bind it to the verified parent URN, and require a unique scoped composer; do not insist on equality with the options-menu author string or silently relax identity checks. On an assertion failure before submit, log `attempted:false` and the failing condition, not an empty AssertionError. Use `button[aria-label="Reply"]` within the exact parent: role-based Reply can match both a wrapper and its nested button.
- The reply composer can be a sibling outside `replaceableComment_`, not a descendant. After clicking the exact parent's Reply trigger, identify the newly opened `commentBox-...` editor with the expected mention. Find its smallest ancestor containing exactly one contenteditable and one exact-text, non-aria Reply submit; reject ancestors containing other comment containers or ambiguous editors. In the observed layout the submit ancestor was six levels above the editor. Assert exact mention + intended text with real keyboard typing and use only that ancestor's submit. Never fall back to global-last or screen proximity. Fresh reload must show exact text under Max with a new URN.
- Reply style: short, plain, no fluff; avoid "real answer"/"useful part"/intensifier copy; skip one-line reactions and commenter-to-commenter threads.

## Fast negative check (notifications)
- `https://www.linkedin.com/notifications/?filter=all`, then click the "My posts" tab → URL becomes `?filter=my_posts_all`. Treat this as a hint only: "No new post activities" can coexist with unreplied external comments on recent posts. Always scan target post comments before declaring no work. Mentions on third-party posts show up under `filter=all` and are out of lane.
- A single-post page rendering only ~2.7k chars of body text is normal here (post + a few comments), not a partial load — check for the post body string before concluding the page is broken.
- `Page.goto(..., wait_until='domcontentloaded', timeout=45000)` intermittently TIMES OUT on heavy `/feed/update/` pages. Use `wait_until='commit', timeout=20000` then `sleep(7)` — page still renders fully and the reply lands.
- The targets-file `comments` field ("1 external / N total") is unreliable: posts whose only comment is Max's own Medium link get labeled `1 external`, and stale entries persist across days. Always re-read the thread before deciding there is no work; 3 of 4 "external" candidates in one scan were Max self-comments.
- After clicking submit the editor often stays mounted (`editor_closed:false`) even when the reply landed. Do not treat that as failure — the fresh reload is the only verdict.

## Reporting destination
- The canonical Notion project title is `Job Ops` (space), not `job-ops` or `JobOps`. Use `notion-publish history 'Job Ops'` and `notion-publish log 'Job Ops' <proof.md>`; read back the exact appended blocks before claiming published.
- `jobops_run_log.py` appends local item rows consumed by the Notion run reporter; its stdout alone is not proof a Notion row exists.

## Pitfalls
- The activity page can render "Nothing to see for now" if read too early/wrong tab — retry with longer waits; the analytics-link selector is the reliable signal.
- Preflight `auth_check.ok:false` may just mean the probed sessions sat on non-LinkedIn pages — verify yourself on `li-p3` before declaring blocked.
- Notion publication uses the EXACT project title `Job Ops` (spaced): `notion-publish log "Job Ops" <report.md>`. A no-match error on `job-ops`/`JobOps` is a naming mismatch, not auth — never report the run unrecorded because of it.
