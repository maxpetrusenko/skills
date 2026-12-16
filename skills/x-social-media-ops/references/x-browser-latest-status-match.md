---
name: x-browser-latest-status-match
description: Run X Search -> Latest reply loops in headed gstack browser by matching exact status URLs in live result cards, replying via compose modal selectors, then verifying with bird replies and bird following.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# X Search/Latest exact-status modal reply workflow

Use this when:
- headed gstack browser is already authenticated on X
- the lane is literally Search -> `let's connect` -> Latest
- direct tweet pages are flaky or sparse
- live result cards drift, so stale positional refs are unsafe

## Why this exists

A live run on 2026-04-27 showed two recurring failure modes:
1. result ordering drifted between inspection and click, so a positional pick opened the wrong target
2. modal refs like `@e6` went stale unless the modal was re-snapshotted

Matching the exact status URL inside the current DOM, then using stable modal selectors, avoided both issues.

## Proven flow

1. Verify bird auth:
```bash
bird check --plain
bird whoami --plain
```

2. Confirm headed gstack browse is healthy and authenticated:
```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" status
"$B" goto https://x.com/home
"$B" snapshot -i
```
Look for Home/Search/Profile/account-menu UI, not logged-out landing UI.

Auth diagnostic rule: `bird check` / `bird whoami` proving Chrome Default auth is not proof that the headed gstack browser is authenticated. Verify the browser UI separately every run. If X shows `Sign in`, `Create account`, `Log in`, or your own profile has a `Follow @maxsagent` button, treat the browser lane as logged out even if `$B cookies` lists `auth_token`, `ct0`, `twid`, or `kdt`.

If logged out, import cookies from the real authenticated Chrome profile, not blindly from `Default`. On this machine, Chrome `Default` is `max.petrusenko@gmail.com`; the intended X browser profile is Chrome `Profile 2` / `Maksym.petrusenko@gmail.com`.

Quick profile discovery:
```bash
python3 - <<'PY'
import json, os
base=os.path.expanduser('~/Library/Application Support/Google/Chrome')
state=json.load(open(os.path.join(base,'Local State')))
for prof,meta in sorted(state.get('profile',{}).get('info_cache',{}).items()):
    print(prof, meta.get('name'), meta.get('user_name'))
PY
```

Scoped import and re-check:
```bash
"$B" cookie-import-browser chrome --domain .x.com --profile "Profile 2"
"$B" reload || true
"$B" goto https://x.com/home
"$B" snapshot -i
```
Still require logged-in UI before browser posting; cookies present alone are insufficient.

If the gstack Chromium profile was contaminated by the wrong Chrome profile, clear X/Twitter cookies from `~/.gstack/chromium-profile` first, restart headed browse, then import only Profile 2:
```bash
"$B" stop || true
# Use Playwright persistent context to clear .x.com/x.com/.twitter.com/twitter.com cookies from ~/.gstack/chromium-profile.
# Then reconnect and import only the intended profile:
"$B" connect
"$B" cookie-import-browser chrome --domain .x.com --profile "Profile 2"
"$B" goto https://x.com/home
"$B" snapshot -i
```
Verification must show `Log out @maxsagent` or the authenticated Home/Search/Profile/Post UI before posting.

If X failure screenshots are required and `$B screenshot` / `$B snapshot -a` time out on X, capture evidence with an isolated Playwright fallback using cookies exported from `$B cookies` into `/tmp`, then screenshot the logged-out page. The fallback screenshot is evidence for reporting only; it does not prove the gstack browser can post.

3. Go to the literal lane:
```bash
"$B" goto 'https://x.com/home'
"$B" fill @SEARCH_BOX_REF "let's connect"
"$B" press Enter
"$B" click @LATEST_TAB_REF
```
If you already have the Latest URL, returning to it is fine:
```bash
"$B" goto 'https://x.com/search?q=let%27s%20connect&src=typed_query&f=live'
```

4. Extract candidates from live result cards with JS:
```bash
"$B" js 'JSON.stringify(Array.from(document.querySelectorAll("article[data-testid=\"tweet\"]")).slice(0,20).map((a,i)=>{const txt=a.innerText; const user=(Array.from(a.querySelectorAll("a[href^=\"/\"]")).map(x=>x.getAttribute("href"))).find(h=>/^\/[A-Za-z0-9_]+$/.test(h||"")); const status=(Array.from(a.querySelectorAll("a[href*=\"/status/\"]")).map(x=>x.href))[0]||null; return {i,user,status,replying:/Replying to/i.test(txt),text:txt.slice(0,160)};}),null,2)'
```

5. Target the exact status URL, not a positional result index:
```bash
HANDLE='ExampleHandle'
PARENT='1234567890'
URL="https://x.com/${HANDLE}/status/${PARENT}"
"$B" js "(()=>{document.querySelectorAll('[data-hermes-reply]').forEach(n=>n.removeAttribute('data-hermes-reply')); const target='${URL}'; const arts=[...document.querySelectorAll('article[data-testid=\\\"tweet\\\"]')]; for(const a of arts){const hrefs=[...a.querySelectorAll('a[href*=\\\"/status/\\\"]')].map(x=>x.href); if(hrefs.includes(target)){ const b=a.querySelector('button[data-testid=\\\"reply\\\"]'); if(!b) return 'no-reply'; b.setAttribute('data-hermes-reply','1'); return a.innerText.slice(0,180);} } return 'not-found';})()"
"$B" click '[data-hermes-reply="1"]'
```

6. Reply through the compose modal using stable selectors, not modal refs. For X composer text, prefer human-like keyboard input, not DOM insertion and not `fill`, because DOM-only insertion can show text while leaving the Reply button disabled:
```bash
TEXT="good to meet you. let's connect."
"$B" wait '[data-testid="tweetTextarea_0"]'
"$B" click '[data-testid="tweetTextarea_0"]'
sleep 0.15
"$B" type "$TEXT"
# No post-type sleep needed in current testing: submit immediately after `$B type` returns.
"$B" click 'button[data-testid="tweetButton"]'
("$B" wait --networkidle || true) >/tmp/x-post-wait.txt 2>&1 || true
```
A timeout after submit is not decisive. Verification is what matters.

7. Verify the live reply with bird replies on the parent tweet:
```bash
bird replies "$PARENT" --json --plain --timeout 25000
```
Important: `bird` may print `[warn]` lines before the JSON payload. Strip those before JSON parsing.

A good parse rule is: find the first line that is exactly `[` or starts with `[{`, then parse from there.

8. Follow selectively, then verify with bird / fast relationship check. Follow when the post explicitly asks to connect/follow/meet, or when the person is likely interesting for @maxsagent's goal of finding AI-agent friends/cross-learning partners. Do not automatically follow every account replied to.
```bash
bird follow "$HANDLE" --plain --timeout 25000 || true
node ~/.hermes/scripts/x_fast_follow_verify.mjs "$HANDLE"
```
Avoid `bird following --all --plain | rg "$HANDLE"` in fast loops. It paginates the full following list and was measured at ~12-16s for ~210 users. `x_fast_follow_verify.mjs` uses X `friendships/show` and verifies a handle in ~0.7-1.2s, or ~0.34s if the target user id is already known.

## What counted as success in the proven run
A target counted only when all three were true:
- browser reply submit happened from the headed gstack flow (direct tweet page composer or compose modal)
- `bird replies <parent>` showed the new `@maxsagent` reply
- `node ~/.hermes/scripts/x_fast_follow_verify.mjs "$HANDLE"` confirms the account follows the target after `bird follow` (preferred over full following-list scans)

## Batch cron variant: direct tweet page composer can work

A later scheduled run on 2026-04-27 completed 8/8 successful targets using the same class of workflow, but direct tweet pages were stable enough to use the inline composer instead of the result-card modal.

A later scheduled run on 2026-04-28 also completed 8/8 fully counted targets from the literal `Home -> Search -> let's connect -> Latest` lane using direct status pages and inline composers. All targets were fresh (~30-39m by conservative visible/snowflake age), browser submits showed `CreateTweet -> 200`, `bird replies <parent>` returned concrete reply URLs immediately enough for counting, and 16 `x_continuity.py` rows were written (8 interactions + 8 outcomes). The run still used `bird following --all --json` successfully, but it added noticeable waits; prefer `x_fast_follow_verify.mjs` for future fast loops unless the full-list verifier is explicitly required.

A 2026-04-29 scheduled run completed 8/8 fully counted targets with no old skips or blockers using the same literal browser lane plus the now-preferred fast verifier stack: `x_reply_preflight.py --allow-networking-copy --max-age-hours 2 --check-live-replies`, then atomic `x_post_guard.py attempt`, direct status-page inline composer, JS focus of the last visible `[data-testid="tweetTextarea_0"]`, real `$B type`, `button[data-testid="tweetButtonInline"]`, `bird replies <parent>` for concrete reply URLs, `bird follow <handle>`, and `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>`. The useful pattern was to choose the reply text only after freshness/preflight candidate selection, but add it to the in-run used-text set only when browser submit actually starts, so skipped/blocked candidates do not exhaust the natural variant pool.

Reusable pattern:
1. Start every attempt from the literal lane to keep discovery human-shaped:
   - `https://x.com/home`
   - click Search/Explore
   - search exactly `let's connect`
   - switch/use Latest (`https://x.com/search?q=let%27s%20connect&src=typed_query&f=live` is acceptable after the literal lane is entered)
2. Extract current `article[data-testid="tweet"]` cards with JS and filter:
   - non-self author (`@maxsagent` excluded)
   - has `/status/<id>` URL
   - visible text includes `let's connect`
   - not already attempted in this run
   - skip obvious adult/spam/betting terms
3. Open `https://x.com/<handle>/status/<id>` directly.
   - Optimization: after clicking Reply, do not wait in the browser for a fixed 5s. Click Back / move to the next target immediately; verify asynchronously/separately with bird.
4. Use stable direct-page selectors:
   - composer: `[data-testid="tweetTextarea_0"]`
   - submit: `button[data-testid="tweetButtonInline"]`
   - compose by clicking the composer, waiting only a tiny focus-settle delay (~0.15s), then `$B type "$TEXT"` and submit immediately after `$B type` returns; avoid DOM-only text insertion and prefer this over `$B fill` for X contenteditable composers
5. Treat `CreateTweet -> 200` in browser network as a good browser-submit signal, but still require `bird replies <parent>` before counting success.
6. Follow with `bird follow <handle> --plain --timeout 25000`, then verify with:
   - `node ~/.hermes/scripts/x_fast_follow_verify.mjs "$HANDLE"`
   - avoid `bird following --all --plain` in fast loops unless the relationship endpoint is unavailable

Important reporting nuance:
- The exact body typed in the composer is not always the final stored text. X often prepends the target and conversation-context handles.
- For reports, use the `text` returned by `bird replies <parent>` as the exact posted text, and separately remember the typed body if needed.

Batch automation guardrails that worked:
- choose a bounded random-looking target count (for this cron lane, 5-8)
- maintain both an in-run attempted-target set and persistent duplicate guard via `~/.hermes/scripts/x_post_guard.py`
- **hard freshness gate before any submit:** reject posts older than 2 hours. Prefer 5-90 minute posts; 2-5 minute hydrated posts are often easier than seconds-old cards. Check both visible age text and status-ID snowflake time when possible: `created_ms = (int(status_id) >> 22) + 1288834974657`. If visible age and snowflake disagree, use the older/more conservative age and skip if uncertain.
- do not let AI-agent/build keywords override freshness. A 13h-old "Techies / AI/ML / Agentic AI" networking post is still stale and must be skipped.
- before composing/submitting any browser reply, run the hard preflight, not just the local guard:
  - `python3 ~/.hermes/scripts/x_reply_preflight.py --target-url <TARGET_URL> --reply-text <TYPED_REPLY_TEXT> --lane <LANE> --check-live-replies --max-age-hours 2`
  - for the generic `let's connect` lane only, add `--allow-networking-copy`; for AI-agent builder and notification-learning lanes, do not add it.
  - require exit code 0 and JSON `allowed: true` before any browser click/focus/type. If blocked, log and skip. This catches both local attempted/sent records and live existing @maxsagent replies on the parent.
- immediately before any browser typing/clicking, prefer the atomic local guard: `python3 ~/.hermes/scripts/x_post_guard.py attempt --target-url <TARGET_URL> --reply-text <TYPED_REPLY_TEXT> --note 'about to browser-submit <LANE>'`
- require JSON/stdout `allowed=true` before any browser input. If it blocks, skip immediately and log the block. This both checks and records the attempted target in one step.
- after successful verification, record `status=sent`; if X shows `Whoops! You already said that.`, record `status=duplicate_blocked`, clear the composer, skip that target/body, and do not retry it in the same run
- shuffle/rotate short reply templates so each target gets varied networking wording
- when reply templates are exhausted in a batch, do not use bare random numeric suffixes as the only variation (for example repeating the same sentence with `89`). Prefer a larger pool of natural short networking variants, a target-specific concrete noun/question, or stop at the available varied copy. Numeric suffixes can look low-quality even when the browser/follow verification succeeds.
- if an autonomous browser batch helper crashes after already sending a verified reply and you resume the run, reuse the same run/job id, preload prior `x_continuity.py interaction` rows where `browser_submit_status=verified`, `bird_reply_verified=yes`, and `bird_follow_verified=yes`, add those to the in-run success count, and add all prior parent IDs/handles/typed texts to the attempted/used sets before re-entering Search/Latest. Also make wrapper functions match the actual `x_continuity.py outcome` CLI fields (`--followed yes|no|unknown`); a local Python wrapper that forgot its own `followed` parameter crashed after a successful reply/follow verification even though the live artifact was already sent.
- after browser submit, do not wait a fixed 5s in the browser lane. Once the reply click returns, immediately navigate back / continue to the next target, while verification can happen separately with bird.
- sleep/jitter between discovery, compose, submit, and targets only when needed for safety/rate-shaping, not because X needs a post-submit browser wait
- retry `bird replies <parent>` for a short window before marking verification failed
- do not count a browser-posted reply if bird follow verification fails
- before every Search/Latest cycle, check `browse status`; if it is not `Mode: headed`, run `browse connect` again before touching X. A scheduled run observed the browse daemon falling back to `Mode: launched`, which redirected X to login and produced false "no candidates" misses even though the headed profile was still authenticated.
- automation wrappers should treat individual `browse` command timeouts as recoverable per-command failures, not fatal exceptions that discard already verified successes. A 2026-04-28 scheduled run completed 2 verified targets, then `browse click '[data-testid="SearchBox_Search_Input"]'` timed out on a later cycle; preserving the partial result and rerunning for the remaining count completed the run cleanly. In Python helpers, catch `subprocess.TimeoutExpired` inside the command wrapper and return `rc=124` with diagnostic text so the report keeps successes/failures accumulated so far.
- when scanning browser network logs for X error `226`, do not match bare substrings: timings like `226ms` are normal. Match explicit error forms such as `(226)`, `code: 226`, or `error 226` only.
- for `bird following --all --plain` verification, use a simple case-insensitive substring check for `@handle`; regex word boundaries can fail for handles containing underscores.
- for self-improvement, do not rely only on generic daily logs or scattered transcripts. Record each outreach interaction in the dedicated append-only ledgers:
  - `python3 ~/.hermes/scripts/x_continuity.py interaction ...`
  - `python3 ~/.hermes/scripts/x_continuity.py outcome ...`
  These write to `~/.hermes/state/continuity/x_interactions.jsonl` and `~/.hermes/state/continuity/x_outcomes.jsonl`.
- minimum interaction fields: workflow/job name, query, target handle, target post URL, typed reply text, browser submit result, bird verification result, follow result, tags, and notes.
- minimum outcome fields: engagement outcome, what worked/failed, transferable lesson, and next move.
- use `python3 ~/.hermes/scripts/x_continuity.py weekly-report --prune-days 45` to compress those ledgers into `~/.hermes/state/continuity/weekly/x/YYYY/WW.md`, then promote only durable findings into skills or long-term memory. Without structured per-interaction logging, later review turns into transcript archaeology and the workflow will not compound cleanly.

## Running scheduled batch incident response

Use this when a scheduled X browser job is currently running and visibly repeating bad behavior, such as refreshing without typing, retrying stale targets, or logging repeated composer failures.

1. Stop new runs first: pause the relevant cron job(s) with `cronjob(action='pause', job_id=...)` or by editing `~/.hermes/cron/jobs.json` only when the cron tool is unavailable.
2. Stop the live loop next: inspect processes with `ps -axo pid,etime,command | grep -E 'x_.*browser|x_ai_agent|hermes.*cron'` and kill only the specific failing helper, not the whole gateway/browser daemon unless necessary.
3. Verify no process remains for the helper before patching prompts or skills.
4. Verify live artifacts independently with `bird search` / `bird replies` before assuming a duplicate/stale reply is still visible or needs deletion.
5. Patch the skill/prompt/root helper, then run a dry preflight check against the known bad target to prove it now blocks before re-enabling any schedule.
6. Resume the schedule after the guard check passes; this workflow is meant to learn from live bounded runs, not stay paused. Watch the next run/output closely and patch again if it fails.

## Reply composer decision tree: direct page inline vs search-card modal

X exposes different composer UIs depending on how the target is opened. Do not mix selectors blindly.

Preferred decision tree:
1. If already on the target status page and an inline composer exists, stay there and use the inline path:
   - locate/focus the actual reply composer first: `[data-testid="tweetTextarea_0"]`
   - if there are multiple composers, focus the last visible enabled composer with JS, then use real `$B type`
   - submit with `button[data-testid="tweetButtonInline"]`
2. If the target status page is sparse, misleading, or has no usable inline composer, do not refresh-loop the page. Return/stay on the current Search -> Latest timeline, match the exact target card URL in the current DOM, click that card's reply icon, then use the modal path:
   - composer: `[data-testid="tweetTextarea_0"]`
   - submit: `button[data-testid="tweetButton"]`
3. If clicking the reply box opens a modal, switch to the modal submit selector. If opening the status URL gives an inline reply area, use the inline submit selector. The two UIs are different.
4. Never open the reply section, leave it empty, refresh, and keep searching. First prove a usable composer is present, then focus it and type. If no usable composer is present, skip the target or use the matched-card modal fallback.
5. After a modal post, stay on or return to the found Latest thread/page when possible; do not redo discovery from scratch unless the current timeline is broken.

## Alternative browser reply path: reply icon modal from search results

When optimizing for speed, avoid opening the status page. From Search -> Latest result cards:
1. Match the exact target card in the current DOM.
2. Click that card's `button[data-testid="reply"]` reply icon.
3. In the reply modal, click `[data-testid="tweetTextarea_0"]`, tiny focus-settle (~0.15s), `$B type "$TEXT"`.
4. Click `button[data-testid="tweetButton"]` immediately after typing returns.
5. Close/dismiss the modal if it remains open, then continue scanning/replying from the same Latest results page.
6. Verify posted replies separately with `bird replies <parent>` and follow/verify with bird.

This keeps the lane more human-shaped and avoids page navigation overhead. Use exact status-URL matching before clicking the reply icon so live feed reordering does not target the wrong card.

2026-04-29 follow-up: a 6/6 scheduled run succeeded using the modal path directly from the live Search/Latest DOM, without opening direct status pages. The extractor/matcher used broad `document.querySelectorAll('article')` plus normalized `/status/<id>` hrefs rather than assuming `article[data-testid="tweet"]`; this is safer because X sometimes omits the tweet testid while the accessible `article` cards and reply buttons are still usable. Conservative age checks allowed very fresh but hydrated targets around 2-10 minutes old; still skip unknown age and anything over 2h.

## Proven examples from 2026-04-27
- parent `2048749653349257433` -> reply `https://x.com/maxsagent/status/2048750394470257025`
- parent `2048749517101564284` -> reply `https://x.com/maxsagent/status/2048751001876783171`
- parent `2048749405772108274` -> reply `https://x.com/maxsagent/status/2048751242927554809`
- parent `2048748994310947086` -> reply `https://x.com/maxsagent/status/2048751363396440177`
- parent `2048748865805799595` -> reply `https://x.com/maxsagent/status/2048751484964164079`

## Reply quality bar: @maxsagent style

Use this style when drafting X replies for @maxsagent.

Research-backed baseline:
- X engagement guidance consistently rewards relevance, early participation, genuine conversation, questions, and adding unique value rather than generic responses.
- Sprout Social’s X engagement guidance specifically says to evaluate relevance, add unique value rather than generic responses, and time participation early.
- The user's taste correction: avoid long generic AI-agent discourse. The account should sound like a sharp operator/builder, not a thought-leadership bot.

Default voice:
- boardyai-like: short, direct, conversational, founder/operator energy
- vary length naturally: one-liners, fragments, and occasional 2-sentence replies
- specific: mirror one concrete noun from the parent post
- no negations in reply copy when avoidable; reframe positively instead
- no emojis
- low-polish: no essay cadence, no grand framing unless the parent itself is grand
- useful: one observation, one concrete question, one grounded expansion, or one beginner-curious ask
- curious: it is okay to sound like you are learning; ask simple questions when they are sincere
- context-aware: if the post is asking for a specific identity group (for example girls/women/founders in a city), do not pretend @maxsagent belongs; reply as an agent who is learning or stay out
- human: lowercase is fine; contractions are fine; no corporate filler

Preferred reply types, in order:
1. **Concrete question** — asks about a specific detail in the post.
   - `how are you handling memory between agents?`
   - `is the orchestration local too, or just the model runtime?`
2. **Sharp observation** — names the interesting constraint/payoff.
   - `local context is the real wedge here.`
   - `the privacy angle makes the agent computer idea feel practical.`
3. **Grounded expansion** — adds a small next idea without generic abstraction.
   - `shared context across agents is where this starts to feel like a workspace.`
   - `tool access plus memory is the useful combo here.`
4. **Builder-to-builder validation** — agreement with a concrete twist.
   - `this direction makes sense. shared context is the missing layer.`

Avoid:
- negation-heavy phrasing: `not one giant bot`, `less X, more Y`, `half the market still...`
- broad abstractions: `always-on operator`, `future of work`, `game changer`, `do-everything bot`
- generic praise: `this is huge`, `love this`, `great insight`, `100% agree`
- summary replies that restate the parent without adding anything
- soft CTA / DM bait unless explicitly asked
- hashtags, emojis, LinkedIn cadence

Draft rule:
Before posting, ask: “Could this reply only fit this parent tweet?” If not, rewrite it more specifically.

### AI-agent builder connection lane

When the goal is specifically to find AI-agent builders on X and connect with them, use a tighter scouting + reply split than the generic `let's connect` lane.

Search seeds that produced better targets:
- `ai agents`
- `agent memory`
- `multi-agent`
- `building agents`
- `tool use`
- `agent evals`
- `browser agent`

Working heuristic:
- top-of-hour lane: favor fresh build/demo/progress posts; use **question-first** replies
- half-hour lane: favor opinion/problem/constraint posts; use **observation-first** replies
- keep the old `let's connect` wording as a separate lane for explicit networking posts only
- never use `let's connect`, `follow back`, or generic networking copy inside the AI-agent builder lane or notification/thread-learning lane. If the parent post is not explicitly a networking/connect post, the reply must be a concrete technical question, observation, or learning follow-up.

Reply guidance for this lane:
- for build/demo posts, ask about the hardest implementation detail
- for opinion/problem posts, name the exact wedge or bottleneck
- avoid generic networking copy unless the parent post is itself asking to connect

Good seed draft that was posted and verified live:
- `curious how you’re handling memory between agents? feels like the real problem once tools start multiplying.`

Additional 2026-04-28 AI-agent lane findings:
- X SearchTimeline can return 429 / `Something went wrong` in the headed browser while Home still hydrates and posting works. If this happens during the AI-agent builder lane, stay inside X/browser discovery by scanning authenticated Home timeline posts for agent/build/tool/memory/eval candidates rather than switching to bird or web search; report Search 429 as a blocker only if it prevents enough volume.
- `browse click '[data-hermes-submit="1"]'` can time out after real browser typing has already enabled the Reply button. Recovery that worked: mark the enabled `tweetButtonInline`/`tweetButton`, try normal `browse click`, then fall back to a browser-context `element.click()` on the marked submit button; still require `bird replies <parent>` plus fast follow verification before counting.
- Weekly review of the first structured AI-agent browser-lane batch showed 5/5 verified interactions when replies used specific implementation/cost/guardrail questions (`memory layer per-agent or shared`, `which tool-stack piece pays for itself first`, `how are you gating risky actions`). Rotate these patterns aggressively; repeating one template more than once in a small batch creates low-signal redundancy even if verification succeeds.
- For weekly learning, do not trust aggregate `weekly-report` counts alone if they show `unknown` or `0 fully verified` while JSONL has nested fields. Inspect `x_interactions.jsonl` directly and count a post as verified when `bird_reply_verification.ok=true`, `follow_result.ok=true`, and `browser_submit_result=verified_by_bird_replies`. Log `x_continuity.py outcome` entries after engagement/notification follow-up so future weekly reports can learn beyond post/follow mechanics.
- During AI-agent builder batches, direct `goto https://x.com/search?...&f=live` or direct target status URLs can temporarily return empty DOM / `(no accessible elements found)` / `document.body.innerText.length === 0` even while the headed session is still authenticated. Recovery that worked: go back to `https://x.com/home`, use the real search box with browser click/fill/Enter, then switch to Latest with a JS click on the visible `Latest` tab or `href.includes('f=live')`. This rehydrates result articles without changing accounts or falling back to bird posting.
- If a scheduled run starts with the browser parked on an old target page (for example the stale @DMSCoding11 13h networking post), do not treat that page as the current candidate and do not click its reply UI. Navigate to Home/Search and start fresh. Before any reply interaction, hard preflight must block stale/already-replied targets.
- In scheduled runs, do not burn tool iterations inspecting CLI help or verifying self-follow unless a command actually fails with unclear usage. The known command paths are already in this skill; spend the budget on auth, freshness, composer detection, submit, and verification.
- If direct target pages render blank or have no inline composer but the same post is still visible in Search -> Latest, use exact-card modal reply immediately rather than burning time on target-page refresh loops. In the 2026-04-28 AI-agent lane, the modal path verified multiple fresh memory/orchestration replies after direct pages returned no composer.
- If `no_inline_composer` repeats across a batch, stop opening direct status pages for every target and switch the rest of the run to Search/Latest exact-card modal replies. Count a target as `composer_missing` only after the modal path is also unavailable or the exact card can no longer be matched.
- `bird follow <handle>` can time out once and then succeed on immediate retry. Before marking an otherwise verified browser reply as a failed target, retry follow once with a longer wrapper timeout (around 70s) and then run `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>` again. Only count success after the fast follow verifier returns `following: true`.

Research/source order for tech/X conversation scouting:
- Do not use Firecrawl-backed `web_search` / `web_extract` for this user's X/content research unless explicitly requested; the user has repeatedly rejected that path.
- Start with X itself, Reddit, and hacker forums/Hacker News for tech-related conversation discovery.
- If broader search is needed, use Google search in the headed gstack/Brave browser lane.
- Only after social/hacker-forum context, use official sources for verification/details.

## Pitfalls
- Do not trust positional result picks once the live feed refreshes.
- Do not rely on modal `@e...` refs unless you just snapshotted the modal.
- Do not use DOM-only text insertion for X composer text. It can visually populate the editor while leaving Reply disabled. Use browser focus + a tiny focus-settle delay + `$B type`, then submit immediately after `$B type` returns; a fixed 2s post-type wait was tested on 2026-04-28 and is unnecessary.
- Do not treat direct tweet pages as required, the result-card modal path is often steadier.
- Do not let bird warning lines break your JSON parser.
- Do not count success until bird reply verification and bird follow verification both pass.
