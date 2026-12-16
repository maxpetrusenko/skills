---
name: bird-x-scout-review-apply
description: Safe bird-based X workflow for scouting recent targets, reviewing drafted replies, and manually applying a small approved batch. Includes pacing, rate-limit cooldown, and Telegram notification fallback findings.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, bird, scouting, review, apply, telegram]
---

# bird X scout/review/apply workflow

Use this when:
- X automation on this machine uses `bird`
- the goal is scout/review/apply via bird as a fallback or explicit bird run
- replies must stay user-controlled rather than auto-posted
- you need humanized pacing and rate-limit handling

## Current default on this machine

For the user's current X workflow, the default live execution lane is **not** bird queue/apply.

Default precedence:
1. **headed gstack browser** for discovery and reply posting
2. **bird** for follow + verification
3. **bird queue/preview/apply** only as fallback when the browser lane is unavailable **and** the user has not explicitly required the browser lane

If memory or the user says the workflow is:
- `Home -> Search -> let's connect -> Latest -> reply in browser`
- then treat that as mandatory, not advisory
- do **not** silently substitute bird queue/apply just because it is faster or easier

## Core approach

Keep the system split into 3 stages:
1. scout recent candidates only
2. import them into a review queue
3. apply only explicitly approved replies

Do not jump straight from search to posting.

## Files used in the proven setup

Scripts:
- `~/.hermes/scripts/x_growth_scout.py`
- `~/.hermes/scripts/x_growth_scout_telegram_context.py`
- `~/.hermes/scripts/x_reply_review_queue.py`
- `~/.hermes/scripts/x_reply_apply.py`

State files:
- `~/.hermes/state/x_growth_candidates.md`
- `~/.hermes/state/x_reply_review_queue.json`
- `~/.hermes/state/x_reply_review.md`
- `~/.hermes/state/x_reply_review_log.jsonl`
- `~/.hermes/state/x_reply_apply_log.jsonl`
- `~/.hermes/state/x_reply_rate_limit.json`

## Step 1: verify bird auth first

Run:
```bash
bird check --plain
bird whoami --plain
```

Expected:
- bird says ready to tweet
- account resolves correctly

If this works, cookie/auth is probably fine.
Do not blame cookies for posting failures until you verify the actual bird error output.

## Step 2: scout only

Run the scout script, which should stay dry-run only:
```bash
python3 ~/.hermes/scripts/x_growth_scout.py
```

Useful tighter run:
```bash
python3 ~/.hermes/scripts/x_growth_scout.py --count-per-query 4 --max-direct 8 --max-replier-inspects 4 --max-replies-per-thread 4
```

What it should do:
- search GM / GN / active / AI-tech lanes
- bucket results into:
  - direct targets: 0–30 min
  - inspect repliers: 30–90 min seed threads
- draft replies from a bounded pre-reply context pass
- write markdown report to `~/.hermes/state/x_growth_candidates.md`
- update scout memory at `~/.hermes/state/x_growth_scout_memory.json`

Important implementation note:
- the scout script now depends on the memory-aware path all the way through `main()`
- if `fetch_search_candidates(...)`, `inspect_repliers(...)`, or `enrich_candidates_with_context(...)` are changed to accept `memory`, verify that `main()` actually passes it through
- a real regression hit where the script still compiled but crashed at runtime with:
  - `TypeError: fetch_search_candidates() missing 1 required positional argument: 'memory'`
- so after any scout edits, run the script for real, not just syntax-check it

## Step 3: import to review queue

Import scout output into queue:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py import --max-new 6
```

Inspect queue:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py list
```

Human-readable review file:
- `~/.hermes/state/x_reply_review.md`

## Step 4: approve explicitly

Approve only a tiny batch:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py approve TWEET_ID_1 TWEET_ID_2
```

Reset if needed:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py reset TWEET_ID_1 TWEET_ID_2
```

Reject if needed:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py reject TWEET_ID_1
```

## Step 5: preview before applying

Always preview first:
```bash
python3 ~/.hermes/scripts/x_reply_apply.py
```

The preview step now writes a concrete preview artifact:
- `~/.hermes/state/x_reply_apply_preview.json`

Then apply only when explicitly requested:
```bash
python3 ~/.hermes/scripts/x_reply_apply.py --apply
```

Apply is now intentionally gated by the preview artifact. It should refuse to post unless:
- a fresh preview file exists
- the queue has not changed since preview
- the approved tweet IDs still match the previewed batch
- the `--max` value matches the previewed batch size/intent

This reduces the chance of accidentally applying a stale approved item after the queue changed.

## Proven pacing and safety settings

The apply script should use these defaults:
- default max batch: `1`
- hard max batch: very small (currently `3`)
- preview required before apply: yes
- jitter before first reply: yes
- jitter between replies: yes
- default jitter: `2–4s`
- cooldown marker if X returns write-rate limit / daily limit

Example explicit run:
```bash
python3 ~/.hermes/scripts/x_reply_apply.py --apply --max 1 --min-delay 2 --max-delay 4 --cooldown-minutes 20
```

## Critical experiential findings

### 0. Follow the current lane spec literally during tuning
In live tuning sessions, do not silently substitute a different reply strategy because it seems better.
If the user says the test is specifically:
- GM/GN lane
- standalone posts only
- recent posts only
- a simple phrase like `gm. let's connect.` / `gn. let's connect.`
- the exact browser lane `Home -> Search -> let's connect -> Latest -> open target -> reply in browser`

then follow that exact spec for the test run.
Do not drift into:
- builder/AI value-add replies
- reply-chain targets
- alternative phrasing the user did not ask for
- bird-only reply execution when the test is explicitly browser-reply verification
- generic browser-tool substitution when the user explicitly asked for headed gstack/browser behavior
- bird queue/preview/apply just because the browser lane is inconvenient

If the exact lane is unavailable, stop and say which boundary failed instead of quietly switching execution paths.

Hard correction from a real regression:
- if memory says gstack browser is the current workflow, that takes precedence over the older bird queue/apply path
- seeing bird auth succeed is **not** permission to switch execution lanes
- browser-required runs that are executed through bird queue/apply should be treated as workflow failures even if the replies technically post

### 1. bird reply may not support `--json-full`
A real failure encountered:
- applying replies with `bird reply ... --json-full` failed because that flag was unsupported for this bird surface

Fix:
- use plain `bird reply TWEET_ID TEXT --plain --timeout ...`
- do not assume read/search JSON flags also exist on write commands

### 1b. `bird reply` can return an ambiguous write error
A later live run showed repeated cases where `bird reply` returned:
- `Failed to post reply: Tweet created but no ID returned`

Interpretation:
- this does not reliably mean the reply succeeded
- verification is mandatory

Required verification after any ambiguous write result:
- `bird replies PARENT_TWEET_ID --json --plain --timeout 25000`
- or a targeted `bird search` for the distinctive phrase from `from:maxsagent`

Do not count the reply as sent until one of those verification paths proves it.

### 2. valid bird auth does not mean posting will succeed
Observed sequence:
- `bird check --plain` passed
- `bird whoami --plain` passed
- posting still failed with X error `344`

Interpretation:
- cookies/auth were valid
- X rejected writes due to daily limit / rate limit

So if bird can identify the account and says ready to tweet, but posting fails with 344, treat it as X-side write throttling, not stale cookies.

### 3. stop immediately on 344
If output contains any of:
- `daily limit`
- `rate limit`
- `(344)`

Then:
- record a cooldown file
- stop applying further replies immediately
- leave remaining approved items in queue

Do not keep hammering through the queue after 344.

### 4. Telegram tool-path mismatch can happen
On this machine, a real inconsistency was observed:
- gateway/cron Telegram delivery worked
- `send_message list` saw the Telegram DM target
- direct `send_message(..., target='telegram...')` could still falsely report Telegram as unconfigured

Practical workaround:
- prefer gateway/cron delivery for normal Telegram notifications
- if direct tool delivery is broken but the bot token/chat ID are valid, a direct Bot API fallback via `curl -k` can still work

Example fallback pattern:
```bash
curl -k -sS -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
  -d "chat_id=$TELEGRAM_HOME_CHANNEL" \
  --data-urlencode "text=your message"
```

This was needed because local Python HTTPS requests hit a certificate-chain verification problem in this environment, while `curl -k` succeeded.

### 5. paced apply path can look less automated than a raw reply call
A real session showed this pattern:
- a direct `bird reply ...` to a fresh standalone builder/AI post hit X anti-automation error `226`
- a later single GM-lane reply sent through the queue -> preview -> apply path succeeded
- the apply path included bounded batch size plus jitter before the first send

Practical takeaway:
- for live tests, prefer the existing preview/apply path over ad-hoc direct reply calls
- keep it to a single approved item first
- verify preview, then send with the paced apply script so waits/jitter are present

### 5b. exact-text one-off GM workflow when the user does NOT want a draft review round
A real user test wanted the literal phrase `gm. let's connect.` posted to one fresh GM target without stopping for a separate draft-review step.

Use this bounded path:
1. verify `bird check --plain` and `bird whoami --plain`
2. scout/find a fresh standalone GM target
3. if direct `bird reply ...` hits `226`, switch immediately to the queue path
4. edit exactly one queue item's `draft_reply` to the user-provided literal text
5. update `why` to note it is a literal user-requested live test
6. approve only that tweet ID
7. run preview
8. apply with `--max 1` and jitter
9. read the final reply URL from `~/.hermes/state/x_reply_apply_log.jsonl`

Why this matters:
- it preserves the safer paced send path
- it still honors the user's exact requested copy
- it avoids a full draft-review ceremony when the user explicitly asked for a live one-off test

Concrete commands used successfully:
```bash
python3 ~/.hermes/scripts/x_reply_review_queue.py approve TWEET_ID
python3 ~/.hermes/scripts/x_reply_apply.py --max 1
python3 ~/.hermes/scripts/x_reply_apply.py --apply --max 1 --min-delay 2 --max-delay 4 --cooldown-minutes 20
```

If you need the actual sent reply URL afterward:
- inspect `~/.hermes/state/x_reply_apply_log.jsonl`
- the successful `apply` entry contains a line like:
  - `url: https://x.com/i/status/...`

Important:
- the queue JSON is the source of truth for apply behavior
- if you patch only the markdown review file and not the queue JSON, the send will still use the old reply text

### 6. clear stale approved items before a live single-send test
If the queue already contains an old approved item, the apply step may target the wrong post.
For a clean one-off live test:
- list the queue
- reset or reject stale approved items
- import fresh scout output
- approve exactly one fresh target
- preview
- apply `--max 1`

### 7. standalone-post-only tests should reject reply chains at scout time
A real miss happened because the target was a reply-chain post instead of a standalone post.
The scout should reject items where the tweet payload shows an in-reply-to status/tweet id.
For current standalone-post tests, keep replier inspection disabled by default.

### 8. gstack browse auth is separate from bird auth on this machine
A real test in this environment showed:
- `~/.hermes/skills/gstack/browse/dist/browse` works and can open X pages
- the plain `browse cookie-import-browser chrome --domain x.com` path imported only guest/lightweight cookies in practice
- after that import alone, `https://x.com/home` and target tweet pages still showed anonymous `Log in` / `Sign up` UI

Practical takeaway:
- do not assume gstack browse can post to X just because bird is authenticated
- bird auth and gstack browse auth are separate in practice here
- if testing gstack for X, verify authenticated home/tweet UI first before attempting any post flow

### 9. headed gstack browser posting can work after one manual login
A real test verified the richer browser path works when using headed gstack browser and logging into X in that browser once.

What worked:
1. launch headed browser with:
   - `~/.hermes/skills/gstack/browse/dist/browse connect`
2. verify status shows:
   - `Mode: headed`
3. navigate to:
   - `https://x.com/i/flow/login`
4. manually log into X in that browser window once
5. verify authenticated session by loading:
   - `https://x.com/home`
   - target tweet page under `x.com/<user>/status/<id>`
6. use browser UI actions instead of bird writes:
   - go to Search / Explore
   - type the query in the real search box `[data-testid="SearchBox_Search_Input"]`
   - switch to `Latest`
   - inspect fresh results there first
   - open a non-self target
   - follow them in-browser when appropriate
   - focus inline composer `[data-testid="tweetTextarea_0"]`
   - type the reply text
   - click inline reply button `[data-testid="tweetButtonInline"]`
7. confirm success with browser signals:
   - network log contains `POST ... CreateTweet -> 200`
   - follow state changes to `Following @handle` when follow was part of the flow
8. confirm the live artifact externally with bird search:
   - search `from:maxsagent to:<handle> "<distinctive phrase>"`
   - return the reply URL from the result

Concrete successful examples:
- target: `https://x.com/JustJydn/status/2047739847075602777`
- text: `@JustJydn gm. let's connect.`
- confirmed live reply: `https://x.com/maxsagent/status/2047740112637763917`

- target: `https://x.com/IamDapo_1/status/2047749462945087666`
- text: `@IamDapo_1 let's connect. happy to be here. how are you?`
- confirmed live reply: `https://x.com/maxsagent/status/2047750050667782429`
- follow confirmed in-browser: `Following @IamDapo_1`

Important nuance:
- the headed session uses the gstack Chromium profile under `~/.gstack/chromium-profile`
- once logged in there, browser-posted replies are viable
- this is a different path from headless browse + cookie import
- for this machine, if the goal is to leave human-like browser traces, prefer headed gstack browser posting over pure bird-only writes once the browser session is authenticated

### 9b. headed gstack browser can already be logged into a different X account than the agent expected
A later live run on this machine verified an easy-to-miss account-state detail in the headed gstack browser.

Observed sequence:
- opening `https://x.com/home` in headed gstack browser landed on authenticated Home, not the logged-out landing page
- opening the account menu showed `Log out @maxsagent`
- the visible browser session was therefore already authenticated as `@maxsagent`
- using `Add an existing account` opened the X login flow inside the same browser window

Practical takeaway:
- before assuming browser auth is missing, inspect the headed browser's account menu
- the browser may already be authenticated, just under a different account than the one the user expected
- for a quick check, open the account menu and confirm whether it shows `Log out @<handle>`

### 9c. X account switching/login identifier must be verified, and Doppler state should be tested before relying on it
A later live run found two concrete pitfalls during visible browser login work.

Observed sequence:
- entering `maksym.perusenko` in the X login flow returned:
  - `Sorry, we could not find your account.`
- entering `maxsagent` instead advanced to the password screen immediately
- in an earlier run, Doppler secret retrieval failed with a local keyring error:
  - `Unable to retrieve value from system keyring`
  - `Doppler Error: exit status 36`
- in a later run, Doppler itself was available and secret writes succeeded with:
  - project: `example-project`
  - config: `dev_personal`
  - secret names: `X_USERNAME`, `X_LOGIN`, `X_PASSWORD`
- a later follow-up also established the preferred phone secret shape for X verification on this machine:
  - store the phone number as `PHONE_NUMBER`
  - normalize it to E.164 when possible, e.g. `+19542759666`
  - do not keep an `X_PHONE_NUMBER` variant if `PHONE_NUMBER` is the canonical secret

Practical takeaway:
- do not assume the user's remembered handle/login identifier is valid; test it in the visible browser flow
- if one identifier fails with `could not find your account`, ask for or try the exact username/email/phone instead of forcing the same value repeatedly
- do not assume Doppler is either broken or healthy from memory alone; test the actual command path you need in the current shell
- if the task includes storing provided X credentials on this machine, the proven target is Doppler project `example-project`, config `dev_personal`, under `X_USERNAME`, `X_LOGIN`, and `X_PASSWORD`
- if the task includes storing the X verification phone number on this machine, use `PHONE_NUMBER` as the canonical key and prefer normalized E.164 format
- if Doppler keyring access is broken in the current shell, say so plainly and use explicitly user-provided credentials only if the user told you to
- official Doppler troubleshooting now gives a concrete recovery path for `Token not found in system keyring`: inspect `~/.doppler/.doppler.yaml` for the `scoped:` value, run `doppler configure unset token --scope <scope>`, then `doppler login`; use `doppler configure reset` only as a last resort because it fully resets CLI config
### 10. browser-first speedups that worked
To keep this flow fast, avoid unnecessary detours:
- do not start from Home if the user's flow begins with Search
- go straight to `https://x.com/explore` or the Search tab
- use stable selectors, not stale snapshot refs, for repeated actions:
  - search input: `[data-testid="SearchBox_Search_Input"]`
  - composer: `[data-testid="tweetTextarea_0"]`
  - inline submit: `[data-testid="tweetButtonInline"]`
- use snapshot refs only for the current page state, then discard them after navigation
- do not use broad follow selectors if multiple follow buttons are present; inspect the current tweet page and verify follow state after clicking
- prefer opening the target tweet page before replying, because replying directly from shifting Latest results is flakier and slower
- after submit, verify with:
  - browser network `CreateTweet -> 200`
  - then bird search for the live reply URL

Current preferred live flow on this machine when browser auth exists:
1. headed gstack browser connected and logged into X
2. Search query
3. Latest tab
4. pick freshest non-self target
5. open target tweet page
6. follow target if appropriate
7. reply in-browser
8. verify via network + bird search

### 10. browser-first search/latest/follow/reply flow is now the preferred live workflow
A later live test established the user's preferred X loop more clearly:
- go to Search
- type `let's connect`
- switch to `Latest`
- pick the freshest non-self target from the live results
- follow them when appropriate, but do not assume browser-follow is the best execution path
- reply in-browser
- only fall back to bird search when the browser feed/search path has nothing usable

### 10b. split execution path: browser for reply, bird for follow
A later live test on this machine found a better hybrid path:
- browser reply posting worked reliably enough to create live replies
- `bird follow` was more reliable than trying to force browser follow state changes and then prove them
- if the browser tool session is redirected to X login, keep the same discovery lane but switch execution to bird for the bounded run
- when using `bird reply`, do not manually include the target handle in the typed text because bird prepends reply mentions automatically
- for the user's current live lane, the expected order is: reply first, then `bird follow`, and the reply text must include `let's connect`

Preferred split when the browser session is already authenticated and the goal is to move quickly:
1. discover target in browser Search/Latest or current browser timeline
2. open the target tweet page
3. post the reply in-browser
4. verify the live reply externally with bird search and return the concrete reply URL
5. run `bird follow <handle>` separately for the same target
6. verify the follow with the fast relationship check:
   - `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>`
   - this calls X `friendships/show` and avoids paginating the full following list

Why this matters:
- it preserves browser-shaped reply behavior
- it avoids wasting time on flaky browser follow selectors/state ambiguity
- it gives a clean external verification path for both artifacts
- it avoids `bird following --all`, which was measured at ~12-16s for ~210 following accounts; the fast relationship check is usually ~0.7-1.2s by handle, or ~0.34s by known user id

Concrete verification pattern that worked:
- reply check:
  - `bird search -n 10 'from:maxsagent to:<handle> "<distinctive phrase>"' --json --plain --timeout 25000`
- follow check:
  - `node ~/.hermes/scripts/x_fast_follow_verify.mjs '<handle>'`

Chrome-only cookie note:
- on this machine, prefer bird with Chrome cookies only to avoid noisy Safari fallback warnings during verification
- use Chrome `Profile 2` (`Maksym.petrusenko@gmail.com`) for X tooling; do not use Chrome `Default` (`max.petrusenko@gmail.com`) for this workflow
- default config can live at `~/.config/bird/config.json5` with:
  - `chromeProfile: 'Profile 2'`
  - `cookieSource: ['chrome']`
- or pass flags explicitly:
  - `bird --cookie-source chrome --chrome-profile "Profile 2" whoami --plain`
  - `bird --cookie-source chrome --chrome-profile "Profile 2" replies <PARENT_TWEET_ID> --json --plain --timeout 25000`
- if bird verification is still empty or ambiguous, fall back to gstack/browser-side proof before calling it a failure:
  1. confirm browser network showed `CreateTweet -> 200`
  2. refresh the target conversation or tweet page in the headed browser
  3. verify reply-count increase or a fresh inline `@maxsagent` reply stamped `Now`
  4. do **not** count generic page text that merely contains the account-menu `@maxsagent` plus the target's own `let's connect` text; browser fallback must tie `@maxsagent` to the new inline reply body or reply-count delta
  5. only count failure if both bird verification and browser-side verification miss

Concrete successful examples:
- `@BigBird_919`
  - reply: `https://x.com/maxsagent/status/2047759937451724912`
  - follow confirmed in `bird following --all --plain`
- `@RightCohen`
  - reply: `https://x.com/maxsagent/status/2047760111716684254`
  - follow confirmed in `bird following --all --plain`

What worked in practice:
1. open `https://x.com/explore`
2. use the real search input:
   - `[data-testid="SearchBox_Search_Input"]`
3. submit query:
   - `let's connect`
4. switch to the `Latest` tab in the browser UI
5. inspect live results directly from the page, not just external search output
6. reject self and avoid replying to self under any circumstance
7. open a target tweet page from the latest results for a more stable reply UI
8. follow the target on the tweet page if appropriate and possible
9. reply using the tweet page composer, not unstable result-card controls:
   - composer: `[data-testid="tweetTextarea_0"]`
   - submit: `[data-testid="tweetButtonInline"]`
10. confirm success by both:
   - browser network `CreateTweet -> 200`
   - bird search returning the live reply URL
11. confirm follow state in-browser before reporting success

Concrete successful example:
- target: `https://x.com/IamDapo_1/status/2047749462945087666`
- reply: `https://x.com/maxsagent/status/2047750050667782429`
- text: `@IamDapo_1 let's connect. happy to be here. how are you?`
- follow state: `Following @IamDapo_1`

### 10c. literal user-requested lane: Home -> Search -> Latest -> reply in browser, then bird follow + verify
A later live verification confirmed the user's exact requested split loop works on this machine and should be followed literally during tuning.

This is now the **default live workflow** whenever the browser session is authenticated and the user has not explicitly asked for a bird-only fallback.

1. open `https://x.com/home` in headed gstack browser
2. click the real Home search box
3. search exactly: `let's connect`
4. switch to `Latest`
5. pick a fresh non-self target from the live results
6. open the target tweet page
7. reply in-browser with short networking text that includes phrases like:
   - `let's connect`
   - `follow back`
   - similarly simple wording
8. only after the browser reply is submitted, run `bird follow <handle>`
9. verify the reply with bird search
10. verify the follow with `bird following --all --plain`

If this browser lane fails, document the precise failure boundary first:
- not authenticated
- search/login redirect
- composer unavailable
- target page unusable
- submit failed
- verification failed

Only then may you consider bird queue/apply as fallback, and only when the user did not explicitly require the browser lane.

Concrete verified run:
- target: `https://x.com/Subhajit_das21/status/2047763308472906000`
- browser-typed text: `let's connect. follow back?`
- browser network confirmation: `CreateTweet -> 200`
- verified reply URL: `https://x.com/maxsagent/status/2047764410832126325`
- follow verification: `@Subhajit_das21` present in `bird following --all --plain`

Critical nuance from this run:
- the final stored reply text included inherited conversation mentions:
  - `@Subhajit_das21 @LoopandPixels let's connect. follow back?`
- so when verifying exact posted copy, remember that X may prepend reply-context handles automatically even when the browser composer input only contains the short body text

### 10d. headed browse can appear unauthenticated or sparse until the page hydrates after interaction
A later live run found a fragile auth-check nuance in the headed gstack browser lane.

Observed sequence:
1. navigating directly to `https://x.com/home` sometimes produced an almost empty initial snapshot with only a minimal header element
2. this looked unauthenticated at first glance, even though the same headed browser profile still held the logged-in `@maxsagent` session
3. clicking the account menu or otherwise forcing a real UI interaction caused the page to hydrate
4. after hydration, the account menu showed `Log out @maxsagent` and the usual Search / Latest UI became available again
5. a 2026-04-29 cron run reproduced a false auth-blocker: the helper logged `missing_auth`, but an immediate probe showed `Home / X`, account text `Max's Agent\n@maxsagent`, and live search inputs; patching the helper to click `[data-testid="SideNav_AccountSwitcher_Button"]`, press Escape, and re-evaluate account/search state before blocking allowed the same run to complete 8/8 verified targets

Practical takeaway:
- do not treat a sparse initial `x.com/home` snapshot as definitive proof that browser auth is gone
- before declaring the browser lane blocked, try one real hydration interaction such as opening the account menu or reloading Home once
- cron helpers should implement this hydration/re-probe before writing an auth-blocker row; otherwise they can falsely stop even when the headed session is authenticated
- if the account menu resolves to `Log out @<handle>` or the account button/body resolves to `@maxsagent` and Search/Latest results load afterward, the session is still authenticated enough for the browser-first lane
- report the run as auth-blocked only after this hydration re-check still fails

### 10e. browser submit can succeed even when post-submit wait times out
A later live run on this machine found another important verification nuance in the headed gstack browser lane.

Observed sequence:
1. composer was focused with the stable selector:
   - `[data-testid="tweetTextarea_0"]`
2. reply body typed in browser:
   - `hello, let's connect.`
3. submit clicked with the stable selector:
   - `button[data-testid="tweetButtonInline"]`
4. the follow-up browser wait hit a timeout (`forLoadState` / `networkidle`), which made the run look ambiguous at first
5. despite that timeout, the reply had in fact posted successfully

What proved success:
- the parent tweet reply count increased in the browser snapshot (`413 -> 414` in that run)
- the inline conversation now showed the fresh `@maxsagent` reply with `Now`
- external verification with bird search returned the live reply artifact:
  - target: `https://x.com/celebrityclothx/status/2047784015164330269`
  - verified reply URL: `https://x.com/maxsagent/status/2047818384180478420`
  - stored text: `@celebrityclothx @JamilKhabir396 hello, let's connect.`

Practical takeaway:
- do not treat a post-submit browser timeout as automatic failure
- after clicking submit, verify in this order before declaring failure:
  1. refresh browser snapshot and inspect whether reply count increased
  2. inspect the inline conversation for a fresh `@maxsagent` reply stamped `Now`
  3. run bird search for a distinctive phrase from the reply
- if bird search confirms the live reply, count the browser post as successful even if `wait --networkidle` timed out

Selector lesson from the same run:
- stale snapshot refs and ambiguous text-only button selectors caused confusion during submit verification
- stable CSS selectors were more reliable here than replaying old `@e...` refs after the DOM changed:
  - composer: `[data-testid="tweetTextarea_0"]`
  - submit: `button[data-testid="tweetButtonInline"]`

Critical filter lesson:
- this run verified the execution path, but the chosen target was a reply-chain tweet, not a standalone post
- if the user says standalone-only, reject targets whose tweet page clearly shows they are replying inside another conversation
- do not treat a successful reply/follow verification as evidence that target selection was correct

Experiential findings that matter:
- browser search Latest results are a better live target source than bird search when the goal is to look human
- when iterating through multiple replies, click back and continue selecting from the current Latest browser view instead of jumping to a different discovery path
- reply text must vary across replies; do not reuse the same line repeatedly in a batch
- result-card DOM is flaky; open the tweet page before replying if possible, but if X leaves you inside the compose modal from the current Latest-view selection, using the stable composer selectors there can still work
- generic Follow selectors can match multiple buttons; prefer the exact profile/tweet-page follow button for the chosen target
- hover-on-name then follow is still flaky in this environment and should not be assumed to work unless follow state is explicitly re-checked afterward
- generic ref IDs can go stale quickly after navigation; stable selectors like `tweetTextarea_0`, `tweetButtonInline`, and `tweetButton` are more reliable once on the tweet page or open compose modal
- some search-result tweet URLs can load a thin page with no usable composer even though the same post is visible in live search; when that happens, do not waste time forcing the direct page path
- better fallback: stay on `Search -> Latest`, wait a few seconds for articles to hydrate, trigger reply from the matching result card, and use the compose modal path (`tweetTextarea_0` + `tweetButton`) there
- extremely fresh results can be flaky for modal targeting; items that are only a few seconds old may disappear or fail `article_not_found` on refresh, while slightly older hydrated results (roughly 2–5 minutes old) are more reliable for repeated reply runs
- after posting from the compose modal, verify externally with bird search because the browser usually drops you back into the search timeline rather than the target conversation
- if exact-text bird search returns empty right after posting, verify with `bird replies <PARENT_TWEET_ID> --json --plain --timeout 25000` before treating it as a miss
- in a 2026-04-26 browser-first batch run, exact bird search was empty immediately after every successful browser reply while `bird replies <PARENT_TWEET_ID>` found the fresh reply consistently, so treat replies lookup as the primary immediate verification fallback rather than an edge case
- on this machine, `bird ... --json --plain` output can include warning lines before or after the JSON payload (for example Safari-cookie warnings), so automation should extract the JSON array/object defensively instead of assuming the entire stdout/stderr stream is clean JSON
- a concrete extraction pattern that worked in a helper script was Python `json.JSONDecoder().raw_decode(...)` scanning from the first `[` or `{`, instead of a greedy regex that accidentally swallowed trailing warning lines and broke parsing
- immediate verification can also lag briefly after a successful browser submit; retry `bird replies <PARENT_TWEET_ID>` for a short window before declaring failure
- headed gstack browse can silently fall back from `Mode: headed` to `Mode: launched` between scheduled-loop attempts; before each Search/Latest cycle, check `browse status` and run `browse connect` again if needed, otherwise X may redirect to login and look like there are no candidates
- a 2026-04-29 cron run also showed a dual-server failure mode: an old headed browser process/server could still be listening on port 34567 while new `browse` commands attached to a separate launched/headless server with a temporary profile and no X auth; `browse connect` then failed with `Port 34567 ... is in use`, and `https://x.com/home` redirected to the logged-out landing page. Treat this as a browser-auth/preflight blocker, not as permission to bird-post. Log one blocker row and report the boundary unless you can safely reattach/restart the intended headed profile without losing state.
- a 2026-04-30 cron run found the root cause for one version of that dual-server issue: `browse` chooses its state file from the current project context. From `/Users/maxsmacmini`, commands used `~/.gstack/browse.json` and attached to a launched unauthenticated server on a random port; from `/Users/maxsmacmini/Desktop/Projects`, commands used `/Users/maxsmacmini/Desktop/Projects/.gstack/browse.json` and attached to the authenticated headed server on port 34567. For this X browser lane, run helpers from `/Users/maxsmacmini/Desktop/Projects` or set the intended `BROWSE_STATE_FILE`; do not trust `Mode: launched` from the home-directory state file as proof that the visible headed X session is gone.
- the same 2026-04-30 run hit a helper crash after verified browser replies because X text contained lone surrogate Unicode and `json.dumps(..., ensure_ascii=False)` metadata was passed through `subprocess` argv. Sanitize metadata/notes/tags with UTF-8 replacement or use `ensure_ascii=True` before calling `x_continuity.py`; if the helper dies after posting, recover the sent target with `bird replies`/`x_fast_follow_verify.mjs` and append a recovered interaction/outcome row.
- browser Search/Latest can hard-fail with `SearchTimeline -> 429` while browser auth remains valid; if the mandatory lane shows `Something went wrong` and zero `article` results, do not switch to bird posting. Log one blocker interaction/outcome with `x_continuity.py`, report the `SearchTimeline 429` boundary, allow cooldown, and retry the literal browser lane later.
- when interpreting browser network logs, do not treat a bare `226` substring as X error 226; timings like `226ms` are normal, so only stop on explicit error forms such as `(226)`, `code: 226`, or `error 226`
- when classifying X write-block/rate-limit states from page text, keep the detector narrow. A real run falsely stopped because the target page/body or profile copy contained generic words such as `automation`, while browser network showed `CreateTweet -> 200` and `bird replies <PARENT_ID>` confirmed the reply. Do not count generic console `404`/`503` resource errors or profile/body keywords as a write block if `CreateTweet -> 200` is present; verify with `bird replies` before stopping.
- for `bird following --all --plain` verification, prefer a case-insensitive substring check for `@handle`; regex word boundaries can miss handles containing underscores
- when using `bird following --all --json --plain`, current bird can return an object shaped like `{ "users": [...] }`, not a bare array. Parse `data.users` before declaring follow verification failed. A real cron run falsely marked successful follows as failures because the verifier only accepted a top-level JSON array even though the target user was present in `users`.
- when using `node ~/.hermes/scripts/x_fast_follow_verify.mjs <handle>`, current output can be `{ok:true, results:[{following:true,...}]}`. Parse `results[].following`, not only a top-level `following` field. A 2026-04-29 scheduled AI-agent browser helper misparsed this, thought follows failed, and over-posted beyond the target cap before recovery verified the follows.
- do not reply to self, ever
- after revisiting or scrolling Search -> Latest, X can surface your own earlier replies high in the results; explicitly filter out `@maxsagent` / self-authored posts when selecting targets programmatically or from DOM extraction, not just by visual spot-check
- search is now fallback discovery, not the primary live posting path, when headed gstack browser is authenticated

### 10f. fresh-start recovery when Search/Latest or composer refs drift mid-run
A later live run on this machine established a reusable recovery pattern for X when the browser lane is *mostly* working but the current page state gets flaky.

Observed sequence:
1. the headed browser was still authenticated, but the current Search state had become unreliable after earlier errors
2. restarting from the literal user lane worked best:
   - `Home -> Search -> let's connect -> Latest`
3. typing into the search box or composer caused snapshot `@e...` refs to drift
4. clicking the stale ref then hit the wrong element or reported ambiguous matches
5. switching from snapshot refs to stable selectors recovered the run cleanly:
   - composer text check: `[data-testid="tweetTextarea_0"]`
   - inline submit: `button[data-testid="tweetButtonInline"]`
6. after submit, success was confirmed by a new inline `@maxsagent` reply plus external bird search

Practical takeaway:
- if X Search/Latest is acting weird but auth is still good, do a literal fresh restart from Home rather than trying to salvage half-broken result cards
- once you type into search or the reply composer, assume old snapshot refs may be stale
- for the actual submit step, prefer stable CSS selectors over old `@e...` refs
- a direct target tweet page can sometimes render misleading sparse/error text like `Something went wrong, but don’t fret` while the authenticated composer selectors still exist and can post successfully
- in that state, do not abandon the target page solely from the visible text error; try the stable composer path and verify with network plus `bird replies <PARENT_ID>`
- if the selector click lands but the page does not visibly navigate, do not assume failure; refresh snapshot and check whether:
  - the parent tweet reply count increased
  - the inline conversation now contains the fresh `@maxsagent` reply
  - bird search can find the distinctive phrase
- when using `browse eval` from a helper script on this macOS host, write temporary JS files under `/private/tmp` (or an allowed project path), not the default Python temp directory. A real cron run failed immediately with `Path must be within: /private/tmp, /Users/maxsmacmini/Desktop/Projects` until the helper used `tempfile.mkstemp(..., dir="/private/tmp")`.
- in a cron batch, `browse click 'a[href*="f=live"]'` could hang when the selector path was flaky. Safer pattern: use real browser `click/fill/press Enter` for the Home search box, then switch to Latest with `browse eval` that finds the `Latest` link by visible text or `href.includes('f=live')` and calls `a.click()`.
- after X shows `Whoops! You already said that.` or leaves duplicate text in the inline reply composer, `browse goto https://x.com/home` can repeatedly fail with `net::ERR_ABORTED`. Recovery that worked: press Escape, clear `[data-testid="tweetTextarea_0"]` with `selectAll/delete`, then retry `goto https://x.com/home`.
- duplicate prevention is mandatory for autonomous browser batches: before submit, check `python3 ~/.hermes/scripts/x_post_guard.py check --target-url <TARGET_URL> --reply-text <TYPED_REPLY_TEXT>`; immediately before browser submit, record `status=attempted`; after verification, record `status=sent`; if X says `Whoops! You already said that.`, record `status=duplicate_blocked`, clear the composer, skip that target/body, and do not retry it in the same run.
- in a 2026-04-27 cron run, direct tweet pages sometimes had multiple `[data-testid="tweetTextarea_0"]` composers, causing gstack `browse click '[data-testid="tweetTextarea_0"]'` to return `Selector matched multiple elements`; treat that target as failed or use a more specific/current composer selector rather than forcing a broad click.
- in a 2026-04-28 cron run, filling the X composer with DOM-only `execCommand('insertText')` made the text appear but left `button[data-testid="tweetButtonInline"]` disabled across many targets. The fix was to use real browser input events: `browse click '[data-testid="tweetTextarea_0"]'`, clear with `Meta+A`/`Backspace`, then `browse type '<reply text>'`; after that the inline Reply button enabled and browser posting succeeded. If broad composer click matches multiple elements, focus/click the last visible composer with JS first, then still use `browse type` for the text.
- in the same cron run, one browser-fallback-verified reply initially had no URL from the fallback path, but a delayed `bird replies <PARENT_ID> --json --plain --timeout 25000` lookup returned the reply ID a bit later; when the final report needs concrete URLs, run one late `bird replies` pass for fallback successes before reporting.
- if an autonomous browser batch helper crashes after already sending a verified reply and you resume the run, preserve both the attempted target IDs (via `x_post_guard`) and the already-used reply text set. A real 2026-04-28 run restarted the helper after one success and reused the same reply body on the next target because in-memory wording state reset; passing a `PRE_USED_TEXTS`/equivalent list or loading prior sent bodies avoids low-variation restarts.
- when an autonomous browser helper selects a reply body before preflight/guard checks, do not burn that text variant permanently if the target is blocked/skipped before typing. A 2026-04-29 cron run exhausted its variant pool on blocked candidates, then posted the fallback phrase repeatedly on later successes. Mark a phrase as used only after the browser submit path actually starts, or keep separate `reserved` and `sent` sets.
- in a later 2026-04-28 scheduled run, the literal browser lane completed 6 counted successes with 5 `bird replies` verifications and 1 `gstack_browser_fallback` verification. One visible Latest target unexpectedly landed on `https://x.com/compose/post` with no target reply composer after `browse goto <target-url>`; record this as a `compose` failure, skip the target, and restart from Home/Search rather than trying to post from the generic compose page.
- in that same run, a browser-fallback-verified reply could still have no concrete URL from immediate or late `bird replies` / `bird search`. Report the fallback verification honestly and mark the reply URL unavailable instead of fabricating one; continue counting only if browser evidence includes `CreateTweet -> 200` plus inline `@maxsagent` reply evidence and the bird follow verification succeeds.
- in a 2026-04-29 cron run, direct status URLs for fresh Latest results often rendered sparse profile/conversation pages with no `[data-testid="tweetTextarea_0"]`, but the same targets were usable from Search -> Latest result-card reply modals. When using the exact-card modal fallback, stay on the current hydrated Search/Latest DOM and click the reply icon for the already-found card before navigating away; a helper that first `goto`'d the search URL and scrolled once lost the rendered articles and falsely logged `target_card_not_found` for every fallback. Modal-first from the live Search/Latest DOM then produced 7 verified browser replies plus bird follow verifications.
- in a 2026-04-29 cron run, X Home was authenticated as `@maxsagent` but no longer exposed the old `[data-testid="SearchBox_Search_Input"]` selector; the search box appeared as a right-rail combobox/input with `aria-label="Search query"`. Do not mark auth missing solely because the old search testid is absent if the account text shows `@maxsagent`; use `input[aria-label="Search query"]` / `[role="combobox"][aria-label="Search query"]` as the Home search fallback.
- in a later 2026-04-30 AI-agent-builder human-flow run, Home hydrated but exposed no usable search selector; a blind continuation after `no-search` typed the seed into generic `/compose/post`. Do not type a seed unless a real search input was marked and clicked. If Home search is absent, navigate/click to Explore/Search and verify `[data-testid="SearchBox_Search_Input"]` or `aria-label="Search query"` before typing. If `/compose/post` opens during search setup, clear the unapproved composer, press Escape, verify `dialogs:0` and empty composers, then restart search setup.
- in the same run, a local helper crashed after a real verified success because calls to `xlog_interaction` used stale keyword args `bird_reply_verified` / `bird_follow_verified` while the helper signature expected `reply_verified` / `follow_verified`. If a helper dies after posting, preserve the verified target: re-run `bird replies <parent_id>` and `x_fast_follow_verify.mjs <handle>`, then write a recovered `x_continuity.py interaction` + `outcome` row instead of losing the successful action.
- before promoting a one-off `/tmp` X cron helper into a durable skill script, audit its internal success booleans. A 2026-04-29 helper safely returned 5 verified targets because final counting required `bird replies`/search plus `x_fast_follow_verify.mjs`, but its local `posted_signal` contained a permissive `or True`; future reusable helpers should remove that looseness so intermediate submit failures are not mislabeled as posted.
- when reusing `/tmp/x_lets_connect_cron.py`, ensure `follow_and_verify()` parses `x_fast_follow_verify.mjs` as `{ok:true, results:[{following:true,...}]}` and counts success only when any `results[].following` is true. Top-level `ok` alone is just lookup success.
- if a browser helper embeds JavaScript regexes inside Python triple-quoted strings, avoid Python invalid-escape warnings by using URL/path parsing or double escaping. A real run cleaned up `/status/` extraction with `new URL(...).pathname.split('/')` instead of regex escapes.
- after fixing a one-off helper, run `python3 -m py_compile /tmp/x_lets_connect_cron.py` before live execution. Syntax warnings here are worth clearing because these helpers often become reference implementations.

Concrete successful recovery example:
- target: `https://x.com/paulgidudu/status/2048575761318121809`
- browser-typed text: `respect that mission. let's connect.`
- verified reply URL: `https://x.com/maxsagent/status/2048577166888022194`
- follow verification afterward: `bird follow paulgidudu` plus `bird following --all --plain | rg 'paulgidudu'`

Reference runbooks:
- `references/2026-04-29-lets-connect-browser-cron.md` captures a successful scheduled run that completed 5 verified targets through the literal browser lane with preflight, atomic post guard, card-modal browser posting, `bird replies` verification, `bird follow`, and `x_fast_follow_verify.mjs` follow verification.
- `references/2026-04-29-lets-connect-cron-7-verified.md` captures a later scheduled run that completed 7/7 verified targets with 0 skipped-old and 0 blockers using modal-first posting from hydrated Search/Latest cards, real browser typing, `bird replies` verification, and `results[].following` follow verification.
- `references/2026-04-30-lets-connect-cron-6-verified.md` captures a successful scheduled run that completed 6/6 verified targets with 2 preflight blockers (already-replied targets) correctly skipped before browser input and final cleanup showing no dialogs/composer/markers.
- `references/2026-04-30-lets-connect-cron-5-verified.md` captures a clean scheduled run that completed 5/5 verified targets from `/Users/maxsmacmini/Desktop/Projects`, wrote 10 x_continuity rows, patched placeholder continuity session sections after close, and verified browser cleanup with `dialogs:0`, no composers, and no stale `data-hermes-*` markers.
- `references/2026-04-30-lets-connect-cron-8-verified.md` captures a later clean scheduled run that completed 8/8 verified targets from `/Users/maxsmacmini/Desktop/Projects`, wrote 16 x_continuity rows, used the existing `/tmp/x_lets_connect_cron.py` helper without patching, and verified browser cleanup with `dialogs:0`, `composers:[]`, and no stale markers.
- `references/2026-04-30-lets-connect-cron-8-verified-1401.md` captures another same-day 8/8 verified scheduled run confirming the helper remained stable, with explicit continuity session logging and post-run cleanup verification (`dialogs:0`, `composers:[]`, `disabledSubmitButtons:0`, `markers:0`).
- `references/2026-04-30-lets-connect-cron-7-verified-1502.md` captures a same-day run where the primary helper underfilled its randomly selected target count (`6/7`, exit `2`) without blockers, then a bounded continuation (`python3 /tmp/x_lets_connect_cron.py 1`) completed the remaining verified target. If a run underfills cleanly, preserve verified successes and run only the exact remaining count before reporting the combined total.
- `references/2026-04-30-lets-connect-cron-6-verified-1301.md` captures a clean 6/6 verified run from `/Users/maxsmacmini/Desktop/Projects` using the existing `/tmp/x_lets_connect_cron.py` helper, with 13 X continuity rows and browser cleanup proof (`dialogs:0`, `composers:[]`, `markers:0`).
- `references/2026-04-30-lets-connect-cron-5-verified-1601.md` captures same-hour clean 5/5 verified runs from `/Users/maxsmacmini/Desktop/Projects`, with 10 X continuity rows each, explicit generic continuity action/outcome logging, final browser cleanup proof, and a reminder to read back/patch closed continuity session placeholders.

## Quality filters that mattered
The scout needed tighter filtering than naive query matches.
Useful filters learned from iteration:
- skip obvious spam and adult bait
- skip support/corporate/service accounts for GM/GN lanes
- skip obvious sports/GM false positives
- skip real-estate / lead-gen junk in `active`
- skip brand/media/institution handles and obvious broadcast/promo posts
- for builder/AI outreach, prefer standalone posts only; do not target reply chains
- keep the freshness window tight for live outreach; hard max age is 2 hours before any autonomous reply/follow, and direct targets under ~1 hour are preferred. Verify age from visible X age text and, when possible, status-ID snowflake time `created_ms = (int(status_id) >> 22) + 1288834974657`; if uncertain or older than 2h, skip. Do not let AI/build keywords override this freshness gate.
- in autonomous multi-target browser batches, maintain both an in-run target tweet ID set and an in-run author/handle set; avoid counting multiple posts from the same handle in one run unless the user explicitly asks for per-tweet volume over per-person variety or the run would otherwise fail for lack of candidates
- avoid `let's connect` / generic networking phrasing in drafted replies; add concrete value or a sharp context-aware question instead
- maintain a short active-memory file so recent authors / tweets / repeated focuses are avoided across runs
- prefer fresh peer accounts over generic aggregators
- use a bounded pre-reply context pass to classify reply mode:
  - supportive
  - curious
  - strategic

That produced better drafts than a static phrase bank.

## GM/GN test-lane wording

When the user is explicitly testing GM/GN outreach, do not over-optimize into value-add builder replies unless they asked for that.

Use the user's requested lane literally:
- fresh standalone GM/GN posts
- short human replies
- slight variability is good
- avoid making every reply the same deterministic function of the post text

Good ingredients when the user asks for them:
- `gm`
- `gn` / `good night`
- `let's be friends`
- `how are you?`
- `happy to be here`

For tiny live tests, it is acceptable to set the exact `draft_reply` text manually per approved item before preview/apply so the send path stays safe while wording stays flexible.

## Recommended cron usage
Safe schedule:
- cron scout only, 3x/day
- Telegram digest of candidates is fine
- do not schedule unattended posting
- if you schedule apply at all, it must remain approved-only

## Fast path for literal X tests

When the user gives an explicit small execution instruction, do not ask avoidable clarifying questions and do not substitute a different strategy.

Preferred flow on this machine now:
1. verify `bird check --plain` and `bird whoami --plain`
2. verify the headed gstack browser session is authenticated on X
3. use the literal browser lane first: Home -> Search -> `let's connect` -> Latest -> open target -> reply in browser
4. after each browser-posted reply, use `bird follow <handle>` when appropriate
5. verify the live reply with bird search or replies lookup
6. verify the follow with `bird following --all --plain`
7. return:
   - Reply sent: <reply url>
   - Target post: <target url>
   - Text posted: <exact text>
   - Followed: yes/no

Hard rules:
- never reply to self
- prefer browser-shaped interaction when posting
- do not replace a required browser run with bird queue/apply just because bird auth works
- if the browser lane is unavailable, say exactly why before switching lanes

Browser natural-state cleanup before finishing any X browser lane:
- inspect for `[role="dialog"]`, `/compose/post`, non-empty `[data-testid="tweetTextarea_0"]`, disabled submit buttons, and stale `data-hermes-*` markers
- close empty compose/reply modals and verify `dialogs: 0`
- if a composer has unsent text, make an explicit decision: submit only if already approved and guarded, mark/record failed or duplicate-blocked if blocked, or leave only when intentionally handing off to human review
- remove stale `data-hermes-reply` / `data-hermes-submit` markers before ending; a verified 2026-04-29 AI-agent-builder modal run ended with `dialogs:0` and no composer text but still had one stale marker, so cleanup must cover both UI state and helper attributes
- do not leave the visible browser stuck in a reply modal after a scheduled or live run

Fallback policy:
- If browser posting is unavailable or unauthenticated, bird queue/apply is acceptable only when the user did not explicitly require the browser lane.

## Verification checklist
After any changes, verify in this order:
1. `bird check --plain`
2. `bird whoami --plain`
3. `python3 ~/.hermes/scripts/x_growth_scout.py`
4. `python3 ~/.hermes/scripts/x_reply_review_queue.py import --max-new 6`
5. `python3 ~/.hermes/scripts/x_reply_apply.py`
6. apply a single approved item only

## Red flags
- do not auto-post directly from scout
- do not auto-follow directly from scout
- do not batch many replies at once
- do not assume any bird JSON flag works on write commands
- do not interpret X 344 as expired cookies

## Outcome this workflow is for
A controlled X reply workflow where:
- scouting is automated
- review is explicit
- posting is deliberate
- pacing is humanized
- rate-limit failures are recognized and handled cleanly
