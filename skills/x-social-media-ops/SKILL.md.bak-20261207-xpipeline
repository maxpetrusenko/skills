---
name: x-social-media-ops
description: "Use when operating X/Twitter workflows for Max/Hermes: scouting targets, reviewing and applying replies, browser-based reply loops, notification triage, scheduled digest posts, builder connection posts, and trending repo posts with verification and pacing safeguards."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, social-media, posting, replies, browser, bird]
    related_skills: [xurl]
---

# X Social Media Operations

## Overview

This is the umbrella for X/Twitter operational workflows that previously lived as one-session skills. Use it for all X posting/replying/triage/digest/repo-promotion work. The exact proven recipes are preserved as reference files; this SKILL.md gives the class-level routing, safety rules, and verification standards.

## When to Use

Use when the user asks to:

- scout X targets, draft replies, review a queue, or apply approved replies
- reply through a headed browser when API/CLI paths are insufficient
- triage notifications and decide which replies deserve engagement
- post or schedule items from a Telegram/AI digest
- write founder/builder connection posts or posts about trending repositories
- combine `bird`, `xurl`, browser/gstack, local ledgers, and manual approval

Do not use for generic social copywriting unrelated to X operational posting.

For completed coding/research work that should become a draft for Max's personal account, first use `x-post-completed-work`. Return here only after Max approves exact text and you need the mechanical X lane: auth, account verification, posting, readback, and logging. Verify the destination is Max's personal account, not an agent account.

## bird network workaround (Node fetch broken on macOS 26 host)

Symptom: every `bird` command prints `❌ fetch failed` (even `bird whoami`), while `curl https://x.com` returns 200 and raw `require('net'|'https')` requests succeed. Diagnosis: Node's undici global `fetch` aborts with "Request was cancelled" on this host; `https.request` still works.

Fix: a fetch shim preloaded with `NODE_OPTIONS`, backed by `node:https`, restores `bird` completely (incl. `user-tweets -n 100 --json`, `analytics`, `whoami`). Keep one at `~/.hermes/cache/scratch/xstyle/fetch-shim.mjs` and run:

```bash
export NODE_OPTIONS="--import file://$HOME/.hermes/cache/scratch/xstyle/fetch-shim.mjs"
bird user-tweets handle -n 100 --json > handle.json
```

Do not chase proxy settings: `env -u HTTP_PROXY -u HTTPS_PROXY` and `NODE_USE_ENV_PROXY=1` both fail; curl works with or without the vault proxy. Also note the `bird` binary is a shell wrapper around `node .../steipete-bird/dist/cli.js`, so any `NODE_OPTIONS` applies.

## Max Host Routing

For Max's fleet, treat the MacBook Pro/local Telegram session as an **orchestrator only** for X. All X/code/browser execution belongs on mini/workers unless Max explicitly gives a current-session override. This includes headed gstack proof attempts, cookie imports, `bird` checks, reply/follow verification, cron patches, and any X browser lane debugging. The parent Telegram session should SSH/delegate/read reports; it should not open X locally “just to show it.”

Original X posts generated from dream/reflection workflows should be drafted on MacBook Pro and handed off to `maxiclaw` for posting. Do not publish those posts directly from MacBook Pro unless Max explicitly overrides. Replies/outreach workflows may have their own established lane; follow the current workflow memory and verify the account before any write.

## Non-Negotiable Safety Rules

1. Verify the active account and auth path before posting. An empty `whoami` result is inconclusive even when `ok=true`; see `references/x-account-identity-readback.md` for the case-sensitive parser pitfall and quote-target verification.
2. Prefer scout/review/apply separation for batches.
3. Do not post from stale approved queues; clear or revalidate old items.
4. Stop immediately on rate-limit, duplicate, or ambiguous write errors.
5. Keep pacing human-scale; avoid bursty apply loops.
6. Verify every posted reply/post with a readback path (`bird`, browser, or `xurl`).
7. **A post Max cannot open is not published.** Every publish report ends with the exact status URL, and it is verified from OUTSIDE the posting lane before the report goes out — read it back with `curl -s "https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a"` and check the author handle, the exact body and the media array. Never rely on the CLI's own `ok`, and never say "posted" without the link in the same message; "i don't see the post" means the verification step was skipped, not that he missed it.
7. If a browser challenge or auth surprise appears, stop and report instead of improvising around it.
8. **Read a tweet with `bird read`, NEVER `bird tweet`.** `bird tweet <arg>` PUBLISHES: its first arg is the tweet TEXT. `bird reply <id> <text>` also publishes. Verified incident 2026-09-12 - an agent ran `bird tweet <tweet-url>` meaning to read the tweet and published that URL as a bare post from @petrusenko_max (live ~4 min, no engagement, deleted after). Before any `bird tweet`/`bird reply`, re-read the subcommand and confirm the arg is text you intend to publish, never an id or URL. If an accidental post does happen: delete it, then verify against the profile timeline with `bird user-tweets <handle>` (a deleted post is absent from the timeline in the incident window) and disclose it - never report the write as unrun.
9. **Confirm a delete path exists before promising cleanup.** Publishing first and cleaning up second only works if the lane can delete. `bird --help` exposes read/tweet/reply subcommands; check for a delete/remove verb (and a GraphQL `DeleteTweet` call) before you tell Max a bad post will come down. When there is no delete path, say so in the same message that reports the post and give him the tap-or-wire choice — never leave a "posted" report implying removable later.

## Workflow Router

### Scout / review / apply replies

Use for outbound engagement at small approved batch sizes. Scout targets, import candidates to a review queue, require explicit approval, preview before apply, and verify posted replies. See `references/bird-x-scout-review-apply.md`.

### Browser latest/status reply loops

Use when exact status-card matching in X Search → Latest or direct status pages is needed. Prefer persistent gstack/browser state, exact URL matching, modal/inline composer decision trees, and post-submit verification. See `references/x-browser-latest-status-match.md`.

### Notification triage and selective replies

Use when reviewing inbound mentions/replies/notifications. Extract cells reliably, rank signal, avoid generic networking copy, enforce duplicate guards before typing, and verify posted replies. See `references/x-notifications-triage-reply.md`.

### Hourly digest / Social Poster feed posting

Use when turning a latest Telegram/AI digest, Social Poster feed item, browser-captured article preview, or one-off Max-approved post into a public X/LinkedIn item. Enforce dedupe, preview-friendly source URLs, scheduler hygiene, one-item-per-run behavior, and media validation before posting. When diagnosing “nothing posted recently” for Social Poster, first check production `/api/health` schedule counts (`dbEnabledCount`, `runtimeRegisteredCount`, `drift`) and the Coolify SQLite `schedules.enabled` rows before chasing publisher auth; a healthy app can still have zero registered cron jobs if all schedules are disabled. If Max asks to “run 1 schedule locally,” treat that as a real public-write request unless code proves an explicit dry-run path; back up SQLite, run exactly one schedule, verify posts/readback, then enable at most the requested production schedule and verify `/api/health` runtime registration.

For Social Poster liked-post autoposting, liking an X post is the publish signal only after the worker is enabled. The worker must queue one scheduled item at a time, paced hourly between 8 AM and 8 PM workspace time with overflow to the next day. Do not publish fallback copy when writer quality, source extraction, OG/native media, or artifact generation fails. Mark the run review-needed, skip queue creation, and notify the social posting Matrix channel with the source URL and exact failure.

For native LinkedIn personal publishing through Social Poster, use LinkedIn REST Posts API version `202506`; older `202401` now fails with `426 NONEXISTENT_VERSION`. Successful creates return the post URN in `x-restli-id`; `GET /rest/posts/{urn}` can 403 without partner read permissions, so verify via the public `https://www.linkedin.com/feed/update/<urn>/` URL instead. See `references/social-poster-linkedin-direct-publish-20260509.md`.

See `references/x-hourly-digest-posting.md` and `references/social-poster-schedule-enable-and-manual-run.md`. For the Reddit/CAPTCHA screenshot failure mode and JSON-first workaround, see `references/social-poster-screenshot-and-reddit-captcha.md`.

### Builder/founder connection posts with cards

Use when creating short relationship-building posts with light-mode image cards. Research live patterns, save Desktop-first assets, and keep the post compact. See `references/x-builder-connection-post-cards.md`.

### Trending/open-source repo posts

Use when posting about repos. Verify the repo, pick grounded details, write a strong hook, include visual guidance when useful, and dedupe scheduled posts. See `references/x-trending-repo-posts.md`.

## Queue / visibility complaint triage

When Max asks `/queue`, says he does not see expected X reply style (for example `let's connect`), or asks whether a run around a specific time did replies:

1. Treat it as an operational state check, not copywriting feedback.
2. Use mini/workers for X inspection. Do **not** open headed gstack/X on the local MacBook Pro to prove anything unless Max explicitly asks for local execution in that moment.
3. Inspect both the queue and the mini/maxiclaw X lane, because the active browser posting jobs usually live on mini while the local queue may be stale.
4. Check:
   - `~/.hermes/state/x_reply_review_queue.json` and `python3 ~/.hermes/scripts/x_reply_review_queue.py list`
   - `~/.hermes/state/x_reply_apply_log.jsonl` for rate-limit / 344 / stale approved items
   - mini `~/.hermes/cron/jobs.json` for the dedicated lane state; note that cron records may use `id`, not `job_id`
   - mini `~/.hermes/state/x_browser_latest_cron_history.json`
   - mini `~/.hermes/state/continuity/x_interactions.jsonl` and `x_outcomes.jsonl`
   - recent mini cron output under `~/.hermes/cron/output/<job-id>/`
5. For time-specific audits, separate **claimed final response**, **structured continuity rows**, **post_guard attempt/sent rows**, and **external readback**. A cron output line saying “replied” is not enough if no interaction row/reply URL exists.
6. If `bird` fails over SSH with macOS Keychain errors (`exit 36`, missing Chrome cookies), do not treat that as “no reply.” Fall back to mini logs/continuity first, then report that live readback is blocked by SSH keychain access.
7. If the expected reply style is missing from recent visible activity, first determine whether the dedicated lane is paused/disabled before assuming the drafting style is wrong.
8. Do not automatically resume a paused public-posting/following job unless Max explicitly asks; report the exact paused job, stale queue items, and clean next action.
9. For the current lets-connect lane, a healthy history should show browser-posted replies containing `let's connect` plus follow verification. Other lanes such as notifications, digest/news, repo posts, or self-replies are not evidence that lets-connect is running.

Time-specific audit recipe and the 2026-05-02 `22:40` case are summarized in `references/x-time-specific-run-audit.md`.

### Autonomous reply decision boundaries

Use when Max asks for no-human/autonomous X replies or critiques the lane for lacking judgment/taste/restraint. Do not solve this with stealth automation. The durable edge is decision boundaries: target selection, negative filtering, novelty constraints, volume control, and visibility/outcome feedback. Default to `uncertain => skip`; a healthy autonomous lane rejects most candidates and posts only a small selected fraction. See `references/x-autonomous-reply-decision-boundaries.md`.

### The x-replies lane (Grok Bot's three routines, run by Hermes)

- **Print the id-to-handle pair before writing drafts.** A swapped candidate id posts the reply into the wrong thread, and neither `bird` nor `x_reply_agent.py` exposes a delete verb, so the mistake is permanent and public. Build each draft from the candidate record (id and author read together), then echo `id author shape len(text)` and check it against the picks before calling `publish`. A reply whose text references a claim the target post never made ("no approvals", when that phrase belongs to a different candidate) is the signature of this mix-up.

The only skill that both a reply job and a like/notification job should use is this one; the lane mechanics live in
`~/.hermes/scripts/x-replies/` (source of truth: `manager` repo, `x-replies/`). Entry point is
`x_reply_agent.py candidates <engage|comments|quote>` then `x_reply_agent.py publish <lane> --drafts <json>`; it is
the only allowed public-write path for replies. Never post a reply with `bird`, the browser or the API directly.

- mode: `~/.hermes/state/x_reply_engine/mode` must exist and say `off`, `dry-run` or `live`. A missing or invalid
  file blocks publishing with `blocked=mode_file_missing` and exit 1. There is no implicit default.
- exit codes: 0 = at least one reply posted (or quiet run), 1 = error or blocked mode, 2 = read-back stop,
  3 = DRY-RUN (drafts only, nothing sent to X), 4 = live run that posted nothing. `posted=N` counts only rows whose
  ledger status is `posted`; drafts never count.
- provider: all three jobs are pinned to `deepseek` / `deepseek-flash`. The old `openai-codex` / `gpt-5.5` pin
  fails with a dead refresh token or `model not supported when using Codex with a ChatGPT account`.
- facts: `~/.hermes/state/x_reply_engine/max_facts.md` is the only source for first-person claims. Never mine cron
  output for facts; those rows are job headers, not things Max did.
- **The priority bar is mechanical.** A `priority: true` draft must be 110-140 chars and contain a digit or a
  6+ char word that appears in max_facts, else it blocks as `priority_too_thin` / `priority_needs_specific`.
  "hundreds of billions" does not count; a real number from work_numbers does. A one-sentence draft that carries
  a work number still passes as `one_liner` (declared shape wins; no classify mismatch check).
- owner attribution: every candidate carries `owner` (the account whose post it is) and, for quote posts,
  `quoted_owner` (the creator credited inside it). Answer `owner`; never attribute the quoted words to them. The
  ledger records both, so a post's real owner is auditable after the fact.
- read-back: `bird reply` adds the parent @handle itself. Send the body without a handle, or the reply ships as
  `@a @a text`; lint blocks `doubled_handle`. Read-back retries, accepts the conversation root as placement, and
  only disarms the lane (`mode=off`) on a genuine mismatch or a duplicate.
- read-back can also reveal extra mentions: the shipped reply may carry @handles taken from the target post, not
  just its author (observed 2026-11-06, a reply to a post that mentioned a third account shipped with both
  handles while the draft had neither). Check the public text after every burst, and skip targets that @mention
  unrelated accounts when an extra ping would be noise. Screen at pick time, not after: any @handle in the
  target's body can ride along, so a post that name-checks a brand or former employer ships as
  `@author @brand text` even when the draft has neither (hiring post naming a former employer, 2026-11-06).
  Whether they ride along is not predictable from the body (2026-11-24: a post listing four handles at the end
  shipped clean, while three other posts with inline handles shipped `@author @brand @person text`), so treat
  any third handle in the body as a likely ping, not a maybe.
  A nonprofit or partner handle counts the same: a reply to a lab announcement that named a charity shipped
  with three mentions (2026-11-24), so prefer a candidate with no third handle unless that mention is the subject.
- **In the comments lane, answer every genuine comment under one Max post in a single burst.** The
  ledger stores the conversation id, so every later run blocks that whole post as `thread_already_answered`;
  inside one run only comment ids are added, so the burst is the only chance that post gets. Pick the shapes
  from `shape_plan` in draft order and skip spam/networking replies ("let's connect and grow together").
- **`follows: []` after a run is usually the daily follow cap, not a follow failure.** Caps are `follow {per_run 3, per_day 6}` and `used_today` counts the ET day, so an evening ET burst can post replies and follow nobody. Check `core.budget(rows,"follow",now)` before investigating bird.
- **The current run's explicit cap overrides a larger engine cap.** Before publishing, compare today's deduplicated ledger usage with the job's stated daily limit, even when pre-run `budget` is positive. The engine configuration may have a higher ceiling. If usage meets or exceeds the job limit, record a cap stop and publish nothing; do not change cron or production configuration during the run.
- **budget arithmetic must dedupe by target.** The ledger writes an `attempted` row and then a `posted` row for
  the same `target_id`; a budget that counts raw rows reads 6 replies as 14 and can zero out the day's allowance
  mid-run, which looks exactly like the lane dying. Count one row per `target_id` (prefer the posted row when
  both exist) and assert the used/total pair in the run output.
- **a deficit needs a bounded top-up, not a bigger schedule.** When posted replies fall under the daily floor,
  fire the lane's own engine once (not `hermes cron run`, which cron_guard can defer by slot window), with a
  cooldown and a per-day spawn cap. Widen candidate freshness before raising caps: a 60-minute window is
  narrower than it looks (measured 14 candidates vs 21 at 90 minutes).
- **A `fire_bad` CRITICAL does not mean the lane is down.** The monitor classifies the model's echoed
  `x-replies:` line; a live fire with `posted>=1` and one guard block exits 0 and is healthy. Triage the
  cron output, ledger blockers, mode and posted-vs-floor BEFORE touching the lane, and fix the layer that
  actually failed. Procedure, classifier truth table and the ~4 min `candidates` runtime:
  `references/x-replies-lane-repair-triage.md`.
- **The canonical quiet line is not a failure.** A live run that prints `mode=live posted=0 (nothing to answer)` exits 0 and is healthy; the monitor must exempt that exact line from BAD_VERDICT matching or it grades every empty queue as CRITICAL (2026-11-13). On a fresh post, `bird replies` returning 0 while the post shows comments means the tool under-reports — use the DOM/API fallback before concluding there is nothing to answer.
- **A 5-slot shape plan needs the repeat slot last, and every earlier draft clean.** `shape_plan` names four shapes
  and repeats one, but the wrapper blocks a repeat until all four shapes have actually posted in the burst. A draft
  blocked for any other reason never records its shape, so one blocked non-repeat draft takes the repeat slot down
  with it (observed 2026-11-06: a blocked one_liner at slot 4 also killed the question at slot 5). Fix the non-repeat
  drafts first and order them ahead of the repeat in the single allowed retry.
- **`shape_question` means the question CLOSES the reply.** A lead-in clause before the `?` is legal; any sentence after the mark blocks with `shape_question: exactly one question, ending the reply` (measured 2026-11-24, burned the single rewrite).
- **The number lint does not credit numbers embedded in product names or approximations.** `v5e-1` and `~11x` in  `maxs_post` still blocked as "numbers not in the post" (extracted tokens `1`, `11`), so a question shape should carry no digits at all rather than quoting the post's figures.
- **A `#` before a number trips the hashtag lint.** `pr #400` blocks as `hashtag` (the check is `(^|\s)#\w`, and `\w` matches digits), so write `pr 400`.
- **Quote-lane ledger rows carry `kind: "quote"`, not a `lane` field.** History and the daily quote cap must be read off `kind`; filtering on `lane` returns zero rows and hides yesterday's quote.
- **The word lint counts `agent` inside paths.** `~/.agent-fleet` matches `\bagents?\b`, so a reply that also says
  "agent repos" trips `repeats 'agent' 2x`. Write "fleet folder" when the sentence already uses the word once.
- **Fix a word-repeat lint block without changing the sentence count.** `one_liner` is checked for exactly
  one sentence, and the repeated-word guard ('so', 'agent' already in 2+ of the last 10 replies) fires often.
  Swap the word or join the clauses with a comma; ending the sentence with a period to dodge the word turns
  the draft into two sentences and fails the second lint (the dominant block pair in the ledger). One retry
  is all the wrapper allows, so check both lints before saving the rewrite.
- **The wrapper can heal a draft and post the healed text, not your draft.** A posted row can carry `healed: true`
  with wording that differs from the drafts file (observed 2026-11-11: a counterexample draft was re-prefixed and
  re-worded before posting). Report and externally verify `posted[].text`, never the local draft string.
- **In the comments lane the number lint reads the COMMENT's text, not Max's post.** A figure that appears
  only in `maxs_post` still blocks (`numbers not in the post or work_numbers/max_facts`). Write comment
  replies without digits, or use a number from `work_numbers` / `max_facts`. Only one rewrite retry exists.

### Reach economics and liked-post voice

- Replies do not inherit reach: measured 2-7 views each regardless of target size, while originals ran ~200
  and the best single post was a quote post. Judge reply lanes on correct-account landings, posting lanes on
  originals and quotes.
- Reach levers that measurably worked: quote posts, a two-post thread with the detail in part two, and the
  link in the FIRST COMMENT so the main post stays link-free.
- No impressions ledger means no impressions claim: verify the analytics table has ROWS, then persist
  per-post views split by origin. State n and the window beside any average (deleted posts bias the mean).
- Liked-post autopost keeps ONE instruction source — writer and reviewer import the same block; an inline
  duplicate later in the prompt is the bug. First person, never narrate the source, no forced @handle, no
  trailing source quote card.
- Owner attribution lives in metadata (`{primary, originator, all, roles}`), never forced into the copy;
  back it with a deterministic narration gate rather than prompt wording.
- **A post needs a view before it has words.** Max's bar for generated content is not character count,
  line breaks or hook formatting: read beyond the source, decide what is true, and assert it (claim →
  stakes → what would falsify it → confidence) BEFORE drafting. Grade a candidate post on whether it
  takes a position the sources support; a tidy neutral summary of a headline fails that test however
  well it fits the platform. Treat "the copy is fine, just long" as a misdiagnosis until the draft has
  a claim in it.
- **Supplying the view as DATA is the fix, not a stronger instruction.** Writer prompts that say "stay
  neutral, do not invent Max's opinion/thesis" are working as designed and cannot be talked into an
  angle; a stage that produces a validated thesis object and hands it to the writer does. See
  `social-poster-ops/references/thesis-stage.md` for the contract.
- **A dropped slot is the failure, not the safe answer.** Max rejects "skipping is a passing grade": a story that fails the gate is sent BACK to the model with the exact validation problems until it passes (three agent attempts, then ship the best evidence-backed version with the claim fitted to the limit). `skip` is reserved for a model that returns nothing parseable — that is a loud run failure to fix, never a quiet missing post. A skipped slot costs reach AND hides the defect; a repaired one teaches the prompt what was missing.
- Naming another account's @handle as the subject of a post ("@someone is questioning…") is a defect,
  not a style choice. Prefer the AGENT path: a review/repair pass that rewrites the attribution out of
  the body and keeps the claim, over a hardcoded verb or handle regex — a verb list misses paraphrases
  ("is questioning", "wonders aloud") and every new shape needs another entry. Keep a deterministic
  check only for things a model cannot be trusted on (digits, raw links, placeholder text), and let a
  handle hit trigger a rewrite rather than a dropped post.

- **One comparison, one baseline.** Every number in a sentence must be measured against the same thing, and the post must name that thing. "same score, half the tokens, half the price" read as three wins over the rival model when the price cut was against the model's OWN preview build — the reader infers a comparison the post never shows. Give each baseline its own clause, or drop the number. Check the arithmetic too: a "−51%" printed beside `$1.36 → $0.70` is a −48.5% claim and reads as sloppy.
- **A second strong model reviews the draft BEFORE the first publish, not after.** Publishing first and discovering the defect second costs a public post you may not be able to remove (see the delete caveat in the safety rules). Run the draft through the best reviewer available (`claude --model opus -p "$(cat prompt)"`) using `templates/post-review-prompt.txt`: does it hold a view or is it a summary with a verdict bolted on (quote the weakest phrase), would anyone stop scrolling at line one, is the falsifier earning its place or hedging, best rewrite inside the limit with the same facts, one structural rule to carry. A second "fail" means the thesis is weak, not the wording — fix the claim, do not republish a reworded version of the same post.
- **One story, one post.** Three attempts at the same headline inside an hour reads as slop on the timeline. Review, then publish once.

Full detail, measured tables and the narration-gate rules: `references/x-reach-economics-and-liked-voice.md`.

### Reviving a dead posting lane (ownership takeover)

When Max says a posting lane "stopped working" and hints at token exhaustion, do not accept that
until you have checked the runner's own last artifact:

1. Read the lane's ledger/tsv (e.g. `~/.hermes/state/x_reply_engine/ledger.jsonl`, a `replies.tsv`)
   and take its newest row with a URL. That row, not the cron status, is the last proof of life.
2. Read the job record: an **agent-mode** cron job whose prompt calls a pre-run script that no
   longer exists exits `[SILENT]` and reports green forever. Compare the `script` path on disk
   before blaming credentials, and check whether the last write predates the config change.
3. Check which host owns the lane (`~/.hermes/scripts/...` may exist on the mini and not on the Mac)
   and which auth path it uses — a locked macOS keychain blocks `cursor-agent` and `bird read`
   on a headless mini even when the token is valid, and a subscription CLI that stopped
   producing days ago is not a token problem you can fix by rotating a key.
4. Rebuild the lane as a `no_agent` deterministic runner with an ordered fallback chain
   (subscription CLI first, then API providers), journaling one line per provider attempt, and
   exiting non-zero when every provider fails. Loud failure plus a journal beats a green silence.
5. **`deliver:` is not a delivery guarantee.** On a host with `platforms.telegram.enabled: false`
   the job logs success and sends nothing. Probe the channel (e.g. Bot API `getMe`) and report
   the probe result, or wire the DM through the Bot API directly.

Adopt what the dead lane measured, not its prompt: a takeover should import the earlier lane's
empirical reach findings (quote posts, first-comment links, event-driven cadence) while replacing
its writer and its delivery path.

### Reply language style for Max

When drafting X replies or suggested reply angles for Max, avoid taxonomy/vibe labels like `warm good-night/reset post`, `ethical AI + connection/boundaries`, `Grok/comparison + personal note`, `curious —`, `interesting —`, `strong angle —`, `sending good energy`, or `hope it compounds`. Those read like an automated reply planner, not a person.

Preferred style:

- Human, useful, and agentic-line shaped: simple phrasing with a concrete observation, tiny framework, practical test, or reusable question.
- Useful to bystanders, not just flattering the target.
- Dumbed down enough that other readers can reuse the idea themselves.
- Vary stance: agree+extend, clarify, counterpoint, tiny checklist/framework, or question with context.
- If a compact scout report shows `angle:` summaries rather than full draft copy, the angle still needs to be concrete enough to guide a human reply.

Examples:

- Bad: `warm good-night/reset post`; better: `gn — getting rest is underrated, sleep well` or `gn — showing up and closing the day is underrated`.
- Bad: `ethical AI + connection/boundaries`; better: `re: ethical AI — where does the gap between principle and practice show up first?`.
- Bad: `Grok/comparison + personal note`; better: `re: Grok — what's one thing it does that others genuinely can't yet?` or `where does the case fall apart under real conditions?`.

### Browser/latest autonomous cron lanes

Use headed browser + bird verification for `let's connect` and similar X outreach, but keep the execution architecture resilient:

- Do not rely on the final LLM response as the only proof of success. Write local run-result/continuity rows during execution; a provider block during final summarization can make a successful posting run look failed.
- For recurring X browser jobs, avoid routing long tool-heavy transcripts through `openai-codex/gpt-5.5` when possible. Provider cyber-safety classifiers have falsely flagged large social/browser automation contexts even when the task was not cyber-related.
- Split deterministic execution from LLM reasoning: browser/search/post/follow/verify should be scriptable and log to files; the LLM should receive compact per-target context only when drafting copy.
- Keep prompts compact and no-skill for cron execution. Avoid dumping full skill text, DOM histories, or large browser logs into the model-visible context.

### Autonomous reply decision boundaries

When Max asks to resume or improve autonomous `let's connect`/builder replies, do not treat the problem as “write better copy.” The durable edge is tighter decision boundaries:

- **Selectivity over quality:** reject most candidates. Prefer early, niche-relevant posts with audience overlap and clear intent/tension/question; skip saturated, stale, generic, or low-overlap threads.
- **Negative filtering first:** uncertain means skip. A good run can be mostly rejections.
- **Novelty memory:** vary structure, stance, depth, and opening patterns across recent replies; avoid repeating hooks, phrasing, or a fixed tone signature.
- **Volume/pacing controller:** start low, avoid evenly-spaced mechanical bursts, and reduce aggressively on low visibility/engagement or hidden replies.
- **Feedback loop:** use continuity/outcome logs to reinforce visible/high-signal reply patterns and retire ignored/suppressed patterns.
- **Positioning check:** replies should support niche authority or point back to strong original content; empty networking replies are not enough.
- **Safety boundary:** do not implement platform-evasion or challenge-bypass layers (proxy rotation, fake-human anti-detection, cookie/auth mutation, CAPTCHA bypass). Robust layers are judgment, restraint, taste, pacing, logging, verification, and stop conditions.

If changing a live lane, patch conservatively, back up cron/scripts first, verify on synthetic/dry-run candidates, then let the scheduled job run or explicitly trigger only when Max asked to resume. The parent Telegram session should orchestrate worker reports, not run the lane command-by-command.
- Add an explicit decision-boundary gate before drafting/posting: selectivity, negative filters, novelty check, volume cap, and visibility/outcome feedback. Do not replace this with stealth behavior such as proxy rotation or fake-human simulation.

See `references/bird-x-scout-review-apply.md` for the detailed browser/latest lane, `references/x-codex-cyber-flag-minimax-routing.md` for the X-specific Codex cyber-policy/MiniMax reroute pattern, `references/x-autonomous-reply-decision-boundaries.md` for the no-human decision-boundary loop, and `multi-host-hermes-orchestration/references/provider-safety-flag-fleet-audit.md` for fleet-wide Codex cyber-policy false-positive handling.

### Read-only X bookmarks learning lane

Use this when Max asks to review X bookmarks, turn them into research, or feed the learning/brain loop. Bookmarks are private/read-only; do not unbookmark, like, repost, reply, or follow as part of this lane unless Max separately asks. For the field-tested 2026-05-03 manual scan, safe-install decisions, cron prompt pattern, and mini/uniclaw auth caveats, see `references/x-bookmark-learning-lane-2026-05-03.md`. For the 2026-05-11 Pareto Code / Credential Pools / Printing Press evidence bank, see `references/x-bookmark-learning-pareto-printingpress-20260511.md`. For the 2026-05-12 Hermes `write_file` risk / Codex goals evidence bank, see `references/x-bookmark-learning-hermes-writefile-codex-goals-20260512.md`. For the overnight `/goal`-style every-30-min learning loop with 8am summary, see `references/x-bookmark-overnight-goal-cron-20260511.md`. For the 2026-05-12 OpenCut/GBrain source-first evidence bank and skip/install judgment, see `references/x-bookmark-learning-opencut-gbrain-20260512.md`. For social line-count/version claims, verify exact PR/version state through GitHub API before repeating numbers; treat tweet totals as snapshot-dependent.

1. Verify account first: `bird --chrome-profile 'Profile 2' whoami` should show `@petrusenko_max`.
2. Fetch a bounded batch and save raw JSON under `~/.hermes/state/x-bookmarks/`:
   ```bash
   mkdir -p ~/.hermes/state/x-bookmarks
   bird --chrome-profile 'Profile 2' bookmarks --count 30 --json > ~/.hermes/state/x-bookmarks/bookmarks-$(date '+%Y%m%d-%H%M%S').json
   ```
3. Resolve `https://t.co/...` URLs before judging a bookmark. Prefer source APIs such as GitHub API/raw README/docs over social hype.
4. Triage into: install/update now, research-only, brain/wiki note, skip. Do not install third-party dashboards/plugins/forks from bookmarks without inspecting README/install scripts and risk; prefer no install when the repo is duplicative, stale, invasive, or production-facing.
5. Preserve provenance with X URLs using `https://x.com/<author>/status/<id>` and source URLs. Write durable findings to gbrain/wiki/skills only when useful.
6. In scheduled-job prompts that say delivery is handled automatically, do not call `send_message` yourself. If a durable report was written or a high-value approval-needed lead was found, return `SENT`; return `NO_REPORT` only for no-action runs.
7. Treat model/provider/credential changes as approval-needed unless the job explicitly asks for maintenance. It is safe to verify local docs/source and write a report, but not to switch Max's active provider, add credentials, or run installers from bookmarks.
8. Mini/SSH caveat: `bird` over SSH can fail with macOS Keychain exit 36 even when browser auth is valid. Treat this as an auth-lane issue, not “no bookmarks.” Use the GUI host where cookies are accessible, or a LaunchAgent/user-session runner; do not copy X cookies between hosts.

### Read-only rumor / invite investigation

When Max asks to find an invite/source/private-group reference from an X screenshot or cryptic thread, treat it as read-only context investigation. Resolve the root/reply IDs, use `bird read/replies/thread/search`, search exact phrases and the author’s prior usage, inspect media via `--json-full`, and stop if evidence points to a joke/vaguepost rather than a public invite. Do not chase private Signal discovery or bypass blocked surfaces. See `references/x-readonly-rumor-invite-investigation.md`.

### Read-only market rumor / account-orbit scan

When Max asks for market/coin/token news from named X accounts and “their following/people they follow,” keep it read-only and source-grounded: fetch recent `user-tweets`, search account-filtered keywords, sample relevant followed accounts via numeric author IDs, and corroborate factual X claims with web/source search before summarizing. Separate direct named-account signal from broader orbit signal and old historical bias. See `references/x-readonly-market-rumor-and-account-orbit-scan.md`.

### Read-only thread extraction

When the browser/X logged-out view only shows the root tweet, use `bird` for read-only extraction before falling back to manual browser work:

```bash
bird --chrome-profile 'Profile 2' thread '<tweet-url-or-id>' --json > /tmp/thread.json
bird --chrome-profile 'Profile 2' replies '<tweet-url-or-id>' --json > /tmp/replies.json
python3 - <<'PY'
import json
for t in json.load(open('/tmp/thread.json')):
    print(t.get('author',{}).get('username'), t.get('id'), t.get('text','').replace('\n',' | '))
PY
```

Use this for reading/research only; it does not post. Still verify the account if any write action follows.

For research-capture threads, assume `bird` may preserve `https://t.co/...` URLs without expanded destinations. Resolve every source-like shortlink before judging the claim, and record the resolved primary/source URLs in the durable wiki/brain note. If the thread points to a paper plus a code link, verify the code link separately; "code coming soon" should be captured as a reproducibility caveat, not treated as an available repo.

## Verification Checklist

- [ ] Account/auth verified before write actions.
- [ ] Posting lane selected from the router above.
- [ ] Dedupe guard checked for the target/status/source.
- [ ] User approval obtained when workflow requires review.
- [ ] If the post depends on a screenshot/image, inspect the screenshot before posting: it must show the intended source content, not a CAPTCHA, login wall, cookie banner, empty page, or unchecked verification checkbox.
- [ ] For Social Poster/browser-screenshot posts, keep an evidence screenshot path from `browser_vision`/Playwright and include it in the final run report or action log.
- [ ] Posted item read back and matched to intended text/target/media. For a reply checked via `cdn.syndication.twimg.com/tweet-result`, `user.screen_name` is the REPLIER (Max), not the target; the target handle rides as the first token of `text`, and any extra leading handle means an unintended mention shipped.
- [ ] Failures/rate limits/challenges were treated as stop conditions.

## Common Pitfalls

1. A valid auth token does not prove writes will succeed; smoke-test or verify with readback.
2. Browser selectors drift; prefer exact status URLs and robust composer decision trees.
3. Do not rely on exit status alone for duplicate guards; inspect JSON/semantic result too.
4. Avoid generic reply copy in notification triage unless explicitly requested.
5. Do not publish screenshots of blockers. If Reddit/X/etc. shows “prove your humanity,” CAPTCHA, login, consent, or a similar checkbox wall, stop and get a human-authenticated screenshot or alternate source instead of posting the blocker.
6. Keep machine-specific scripts and ledgers in references, not in the class-level instructions.
7. For Reddit-sourced Social Poster items, browser screenshot fallback is the last resort. Try Reddit `.json?raw_json=1` or `.rss` with a browser-like User-Agent first; often the post title, selftext, metrics, permalink, and preview image are available without triggering the browser challenge wall.
8. Social Poster schedule operations are side-effecting even when run “locally” if the local DB/platform credentials point at real X/LinkedIn accounts. Back up the DB, choose exactly one schedule, and verify via `pipeline_runs`, `post_targets`, public readback, and production `/api/health` before reporting success.
