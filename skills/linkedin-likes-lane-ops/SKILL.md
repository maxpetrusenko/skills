---
name: linkedin-likes-lane-ops
description: Use when running the LinkedIn likes cron lane.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [linkedin, cron, likes, engagement]
    related_skills: [linkedin-connect-lane-ops, linkedin-dm-lane-ops, linkedin-hiring-posts-lane-ops, linkedin-own-post-replies-lane-ops]
---

# LinkedIn Likes Lane (engagement) Operations

## When to Use
- Running the daily "likes" engagement lane cron on the mini (like up to 17 relevant feed posts per run; 50/day across three runs).
- Debugging like clicks or verification in the li-p3 browser.

## Environment
- Chrome clone chrome-work on CDP 9334; agent-browser session li-p3. Open your own tab labeled `engage-likes`; close it at the end (`tab close engage-likes`); never switch to, navigate, or close other tabs. Pin the tab (`tab engage-likes`) before each transition.
- Prompt/gate/state: `~/.hermes/scripts/linkedin_engage_context.py` (lane likes).
- Record every like: `python3 ~/.hermes/scripts/linkedin_engage_context.py record likes --action like --url <permalink-or-author-url> --key "<name>: <first 60 chars sanitized>" --name "<name>" [--headline "<title, company>"] --verified true|false`. Counts include only `--verified true` rows; the skip list dedupes by set.
- STOP gates: `state/linkedin-lane.STOP`, `state/linkedin-likes.STOP` checked before every action; act only 08:00-22:00 ET. Randomized pause between likes via agent-browser `wait 8000-25000` (single waits only; no shell sleep).

## Feed DOM + like flow (proven 2026-10)
- Cards: `div[role='listitem']` containing `button[aria-label^='Reaction button state']`; card identity = `componentkey` stable token between `update-card-focus` and `FeedType_` (match with `includes(token)`; suffix varies by sort).
- Like state: `no reaction` = not liked; `Like` = liked. Plain Like only, never other reactions.
- Post text: `[data-testid='expandable-text-box']`; whitespace-collapse.
- Scroller: the `main` element (`main.scrollTop += 1000`, dispatch a scroll event); window scrolling does nothing.
- Find, tag, click: sweep top-down (set `scrollTop=0`, then +1000/step with ~1s waits), locate the card by token, confirm unliked, tag the button `data-hermes-target="1"`, `scrollIntoView` if offscreen, then `click "[data-hermes-target='1']"` (fallback JS `el.click()` if covered/missed). Cards unmount and the feed reorders: NEVER click by stale index; re-find right before each click.
- Text guard: compare ASCII-sanitized text on BOTH sides (map `[^\x20-\x7E]` to space, collapse whitespace) - raw compares false-negative on curly apostrophes and emoji.

## Pitfall: fleet-auth exit 75 with "lane Chrome is running (pid N) but port 9334 does not answer" = HUNG Chrome, not auth
Chrome main pid alive but its DevTools HTTP endpoint hangs (curl /json/version times out; lsof still shows LISTEN). The launchd supervisor logs `WARN chrome-p3 process is running but CDP :9334 is down; not touching it` and will NOT relaunch while any process on the profile exists. SIGTERM is ignored by a hung Chrome. Recovery: check the lane is idle (`python3 ~/.agent-fleet/bin/lane_relaunch.py chrome-work --dry-run` -> "idle"; it refuses if a job finished <300s ago — wait it out), then `kill -9 <pid>` the Chrome main process (helpers exit with it), wait ~10-20s: the com.max.chrome-work supervisor (plist in ~/Library/LaunchAgents.staggered/, log ~/Library/Logs/chrome-work-supervisor.log) relaunches Chrome and logs `launching chrome-p3`. Confirm curl /json/version answers, then `fleet-auth check --automation linkedin-likes --json` (exit 0, ok_op "cdp page signed in") and probe /in/me/ -> max-petrusenko-40574b4a before running the missed batch. chrome-work has a launchd supervisor but NOT under ~/Library/LaunchAgents — `launchctl print gui/$(id -u)/com.max.chrome-work` shows its path; other chrome-work lanes (connect, comments, medium, airbnb) are dead too while CDP is down.

## Pitfall: cron-guard `AUTH-BLOCKER ... fleet-auth exit 75` can be a stale cdp_error
At 16:56 the guard skipped this lane because `browser-linkedin-chrome-work` was `cdp_error`; Chrome was relaunched at 17:10 and `fleet-auth check --automation linkedin-likes --json` exited 0 with `cdp page signed in`. Before reporting "sign-in needed", re-run that check, then verify `/in/me/` is exactly `max-petrusenko-40574b4a` in the lane tab. Exit 75 from the guard is generic (it also masks raw 77); a fresh check plus identity probe is the only proof of a real logout. If both pass, execute the missed batch.

## Pitfall: `ab-lane <lane> close` cannot close the last tab
With chrome-work down to one tab, close returns `Cannot close the last tab` (rc 0) and the tab stays on whatever page the run ended on (often the reactions page). Navigate it to `about:blank` with a normal `ab-lane <lane> open about:blank`; never force-close another tab.

## Pitfall: sort control is sometimes a div with role=button
Locate `Sort by: Top` among `button,[role=button]`, not only native buttons. The Recent option can have role `menuitem` or `menuitemradio`; match its exact trimmed text. A missing native button does not mean auth expired. Probe URL, login fields and notices separately.

## Bounded reactions verification
Read individual `main [data-testid=expandable-text-box]` bodies and ascend only to the first non-main ancestor containing `Max Petrusenko likes this`. Return the body prefix plus a short author header, then match both the normalized body and author. This avoids whole-page text dumps while proving each target. Stop ascent before MAIN and cap ancestor depth.

## Pitfall: sort resets on every load
Fresh feed loads default to "Sort by: Top", whose posts differ from "Recent"; recent targets then look missing and full sweeps find nothing. After EVERY feed open: click the `Sort by:` button, wait 1500, click the `[role='menuitemradio']` with exact text `Recent` inside a `[role='menu']`, wait 3000, confirm it reads `Sort by: Recent`.

## Pitfall: `eval` returns a JSON-quoted string (double-parse)
`agent-browser eval` prints the value JSON-encoded, so a JS `JSON.stringify({...})` comes back as `"{\"st\":\"TAGGED\"}"`. A single `json.loads` (or grepping the `{...}` span) fails and an unguarded loop reads that as NOTFOUND — 40 wasted scroll steps per target and zero likes with no error message. Always `json.loads` the whole output, then `json.loads` again when the result is a string. Also build author URLs as `h.startsWith("http") ? h : origin + h`; feed hrefs are sometimes absolute (naive prefixing produced `linkedin.comhttps://...`).

## Pitfall: reactions-page cards are not `main li` (empty innerText)
On `/recent-activity/reactions/` the update containers are not `main li` - each `li.innerText` is just `"Posts"` (24 cards, ~1.3k chars total), so an `li`-based collector silently reports every like unverified. Read `main.innerText` once and slice a window around each `"likes this"` occurrence instead: `let i=-1; while((i=t.indexOf("likes this",i+1))!==-1) out.push(t.slice(i-140,i+520))`. ~29 windows per load; scroll +1500 and append per step for full coverage.

## Pitfall: punctuation drift breaks prefix matching on the reactions page
The feed body and the reactions card body do not always agree on spacing after punctuation (feed `IPOs are cool.Extracting`, reactions `IPOs are cool. Extracting`), so a 15-45 char prefix match fails while the like IS there. Strip all non-alphanumerics on both sides (`re.sub(r"[^a-z0-9]+","",s.lower())`) and match 60/45/32/22/15-char prefixes of the packed string. That took this lane from 6/8 to 8/8 confirmed.

## Pitfall: reactions-page verification is a prefix-in-card check, not prefix-of-card
The liked card's body sits AFTER the actor header (`Feed post Max Petrusenko likes this <name> <headline> <body>`). Slicing card innerText to 260 chars truncates many bodies and reports real likes as unverified. Collect 700 chars per card over a full sweep (14 steps) and test `body_prefix in card_text`; confirm the match also contains `likes this`.

## Pitfall: a live session can be the WRONG identity (not a login wall)
The chrome-work LinkedIn session can be logged in as a different profile (seen 2026-11-21: `/in/me/` -> `/in/maxs-agent-695bb1419/`, feed loads normally, no login form). Never treat "feed renders, no password field" as auth proof. Assert the exact required slug (`max-petrusenko-40574b4a`) in `/in/me/` before any action; a mismatch is a blocker with zero likes attempted. Check the checkpoint ledger too: a same-day `blocker` from another lane (e.g. `/checkpoint/lg/floe-profile-submit`) means the session is mid identity change, so stop even if the feed looks healthy. Acting there would like posts as the wrong account, and the reactions-page URL used for verification belongs to Max, not that identity.

## Pitfall: reactions page lags behind a like
Verify ONLY by fresh read of `https://www.linkedin.com/in/max-petrusenko-40574b4a/recent-activity/reactions/` (match a prefix of the post text at 45/32/22/15 chars, whitespace-normalized; context shows `Max Petrusenko likes this`). The page runs ~15-45 s behind a new like. Check at +6 s; miss -> wait 12 s, reload, recheck; miss -> wait 18 s, reload, recheck; then accept unverified. Single-check verification produces false negatives.
- Batch-verify the whole run once at the end by sweeping the reactions page (~10 scroll steps) and matching every `runlog_text.tsv` key; expect the LAST like or two to miss on that first pass and show up on one more reload ~60 s later, so re-check only the misses rather than replaying the full sweep per like.
- Reactions cards rarely expose `/feed/update` permalinks; fall back to the author profile/company URL for `--url`.
- **Post-click `Like` state can be a false positive.** Oct 30 2026: a card read `Reaction button state: Like` 5 s after the click but never appeared on the reactions page across three reloads (~7 min). Treat such a like as UNVERIFIED in the report even though the record row says true; do not inflate the confirmed count. A `repost` card is the usual suspect.
- **A reloaded feed loses targets.** After `open /feed/` + `ensure_recent2`, previously liked cards may not be in the first load at all; re-locate by 30-char normalized prefix over a scroll sweep before concluding a like reverted.

## Pitfall: card innerText line 0 is the literal string "Feed post"
A JS `authorOf(card)` that takes `lines[0]` as the author returns the name `Feed post` for every card, because the feed header block starts with a `Feed post` line before the actor/author line. Drop a leading exact `Feed post` line first, then apply the actor-phrase rule. Cheaper still: trust the reactions-page names during verification and record those, since that page renders the author cleanly.

## Pitfall: card header parsing (actor phrase + sanitized bullet)
Header lines after `Feed post` are `[<actor> commented|likes this|celebrates this] <author> <degree> <headline...> <time>`. Match the actor phrase first, else line 0 is the author. `•` is non-ASCII, so after any `[^\x20-\x7E]` sanitize the degree line collapses to `1st`/`2nd`/`Following` (not `• 1st`): drop those exact tokens, then collect headline lines until the first `\d+[mhd]` time token, skipping `Follow`, `View my ...`, `Visit my ...`, `N followers`, `Promoted`. Skipping this yields commenter names (a `• 2nd` commenter link beats a `• Following` author) and empty headlines.

## Pitfall: pre-cleaned needles lose diacritics and break prefix matching
Building `targets.tsv` needles with an ASCII `[^\x20-\x7E]` -> space clean turns `a` with grave (`fait à notre`) into `fait  notre`, while reactions-page packing uses NFKD (`à` -> `a`) giving `faitanotre`. The packed prefixes then diverge at that char and all of 60/45/32/22/15 fail even though the like is on the page. Keep the raw post text for the needle and let the matcher pack it; never pre-strip accents when composing verification needles. Confirmed 2026-12-10 (Pascale Garcia post, verify_safe reported 16/17, targeted body-only prefix check found it).

## Pitfall: sanitized actor names break reactions-page name matching
`clean()` maps accents to spaces (`André` -> `Andr`), so `verify_safe.py`'s packed-name test misses a like that IS on the reactions page. For any single unverified target, re-check by body prefix only at 60/45/32/22/15 chars with the `likes this` ancestor guard; confirmed 17/17 this way. When cloning a run dir, sed the date in `verify_safe.py` too, not just `li.py`/`scan.py`/`batch.py`/`run_safe.py`.

## Pitfalls
- **Strip emojis from `--name` and `--key` at target-build time.** Actor names like `Patrick Garrity 👾🛹💙` and emoji-leading post text leak into Notion rows; the content rules forbid emoji in anything written. Sanitize non-ASCII (`[^\x20-\x7E]`) before composing the targets line.
- **A topical whitelist/regex under-samples the Recent feed.** A scan of 45 unique cards passed only 4 through a topic+blocklist filter while ~16 were clearly relevant. Scan into `scan_steps.jsonl`, then pick targets by reading the card dump and choosing by judgment; use regex/filters only to drop promoted, already-liked, and hard-blocked (tragedy, politics) cards.
- **Repost/comment cards: the first `/in/` link is the feed actor, not the post author.** The card header reads `Feed post <actor> commented|reposted this|likes this <author> <degree> <headline> <time>`. Parse the author after that phrase for `--name`/`--headline`; the `--url` fallback will still be the actor's profile because these cards expose no `/feed/update` permalink.
- **Reactions-page prefix check: retry shorter prefixes.** A 40-char body prefix can MISS a like that is really there (whitespace/truncation differences); re-check the same card text at 32, 22, then 15 chars before calling it unverified.
- **Engineering-looking posts can be promoted cards.** `FIND_SKIP promoted` is a correct skip, not a failure; do not record a row for it and do not retry it.
- **Componentkeys re-key on every reload.** LinkedIn reassigns `componentkey` tokens when the feed is re-rendered, so token-based FIND after a page churn returns NOTFOUND for posts that are visibly still there. Match by ASCII-normalized text prefix (first 40 chars) instead, and like soon after the scan: sweep -> pick -> like in one stretch, no navigation between likes (`scripts/like_text.sh` does this and already exists in the lane skill). Navigating away between every like is what burns targets.
- **Concurrent lanes steal your tab.** agent-browser's "current tab" follows Chrome focus, so a parallel lane with a stale saved tab id (`ig_engage.ensure_tab`) calls `tab new` and lands on whatever tab was focused last - including yours, seconds after you create it. Before starting, `ps aux | grep -E "ig_(like|follow|unfollow)_daily"` and check the other lane's jsonl mtime; if a lane is mid-run, wait for the process to exit rather than fighting it.
- **Mid-run logout is a blocker, not a retry.** `/feed` -> `/login?session_redirect` and `/in/me` -> `/authwall` means the session expired: record a blocker, close your tab, tell Max to re-auth manually. Never try to log in.
- Feed interleaves ads/promoted and staffing-agency spam; skip both.
- If a target cannot be located after a full double sweep, check the sort state first (Pitfall 1); two consecutive not-found targets = stop. Enforce this threshold inside every batch runner, not only in the controller. After reactions-history navigation, re-scan the current feed and choose fresh targets rather than replaying the pre-navigation candidate queue; the For you feed can replace the entire set, and some layouts expose no Recent control.
- On any real LinkedIn notice (checkpoint, CAPTCHA, unusual activity, restriction notice) or an action failing twice: stop, record a blocker via `record likes --action blocker --text "<what LinkedIn showed>"` (the blocker is also the report's final line), close the tab.
- Record corrections: if a like recorded `--verified false` is later confirmed (lag), append a second row `--verified true` with the SAME key - counts reconcile and the set-based skip list stays clean.

## Pitfall: `like_text.sh` dropped `--headline` from the record call
Its targets format was 5 fields (`id|token|name|url|needle`) and it recorded with `--name` only, so Notion run reports showed titles as empty. Use 6 fields `id|-|name|url|needle|headline`, read with `read -r tid ttok tname turl tneedle thead`, blank out a `-` placeholder for the optional field, and pass `--headline "$THEAD"`. A 5-field row under a 6-field `read` is harmless only because the needle is truncated to 40 chars.

## Pitfall: tab-separated target plans silently swap fields when a field is empty
`while IFS=$'\t' read -r a b c d e` collapses CONSECUTIVE tabs into one delimiter, so a row `L01\turl\tName\t\t<key text>` reads `d=<key text>` and `e=`. The record call then ships the post text as `--headline` and an EMPTY `--key`, so counts are right but the dedupe set falls back to the author URL and later runs skip every post by that author. Emit a non-empty placeholder for optional columns (or space-pad) and assert `--key` is non-empty before recording. Repair past rows by copying `headline` into `key` and clearing `headline` (backup the jsonl first) rather than appending duplicates - appended rows inflate the verified count.

## Pitfall: `filter_cards.py` dies on emoji with UnicodeEncodeError
`json.dumps(cards, ensure_ascii=False)` into a utf-8 file raises `surrogates not allowed` on posts containing emoji halves, which kills the sweep for every remaining step (SUMMARY_missing) while looking like an empty feed. Use `ensure_ascii=True` for `cards_audit.jsonl`.

## Pitfall: notice-keyword scan on body innerText false-positives on post text
Scanning `document.body.innerText` for words like `checkpoint`, `restriction` or `captcha` matches ordinary post bodies (a post about durable workflows literally contains "resumes from its checkpointed state"), which reads as a LinkedIn warning and aborts a healthy run. Check notice containers only - `[role=alert]`, `[role=dialog]`, `.artdeco-inline-feedback`, `.ip-fuse-limit-alert` - plus the URL (`/checkpoint`, `/authwall`, `/login`). Body-text keyword hits are not notices; confirm the surrounding 90 chars before recording a blocker.

## Verification safeguards
- **Two-phase record keeps counts exact.** `batch.py` writes one `--verified false` row per click; a single end-of-run reactions sweep (`verify_final.py`: 14 scroll steps, 700-char windows around `likes this`, packed-prefix match at 60/45/32/22/15) then appends ONE `--verified true` row per confirmed key. Verified 2026-11-07: 17 likes on top of 14 -> `like_today` went 14 to 31 exactly. Never add a true row when that key already has a true row today.
- **Make reactions verification idempotent.** `record --verified true` appends a new row every run and counts are row-based, not key-deduped: running the same 14-target verifier twice plus an earlier hit produced `like_today: 29`. Before verifying, read today's `state/linkedin-engage/likes.jsonl` and verify ONLY keys that have a false row and no true row; never replay the whole target list. Repair an inflated ledger by backing up the jsonl and keeping the first true row per key (counts drop back to the real number).
- Do not use `scripts/like_text.sh` unchanged as a verified-action recorder: it currently marks a post-click button state as verified without a fresh reactions-history read. Defer recording true until author plus post text appears under `Max Petrusenko likes this`.
- Normalize author names with Unicode NFKD before stripping non-alphanumerics; otherwise `Andre` fails to match `André` despite the correct post appearing in history. Keep the independent post-text match.
- Capture the actual card text immediately before the click and derive the first-60-character dedupe key from it, not from a hand-written targeting needle.

## Pitfall: cloning a run dir must sed EVERY python file with a RUN path
`scan.py` also hardcodes `RUN`; sedding only `li.py`/`batch.py`/`verify_safe.py` makes the scan write `cards_fresh.jsonl` into the PREVIOUS day's dir, so the new dir looks empty and you silently overwrite yesterday's evidence. After cloning, `grep -l '<old-date>' *.py` and fix all of them, then confirm the new `cards_fresh.jsonl` mtime is now.

## Pitfall: scan.py run on the reactions page returns garbage
After a verification sweep the lane tab sits on `/recent-activity/reactions/`, where a scan yields a big card count with `unliked: 0` (reaction-button aria labels are absent/altered). Re-open `/feed/` before any scan, and check `location.pathname` in the probe when `unliked` comes back 0.

## Pitfall: verify only the tail batch instead of replaying everything
`verify_safe.py` replays every target in `actions.jsonl` (3 full sweeps, minutes). When a later batch is added, verify just its ids: one 12-step `main.innerText` sweep packed with `[^a-z0-9]` plus 60/45/32/22/15-char prefix matching confirmed 3/3 on the first attempt ~20 s after the click. Keep a `verify_some.py <ids...>` helper that filters `actions.jsonl` and skips keys already having a true row today, so re-runs stay idempotent.

## Runner guard placement
- Put STOP-file and ET action-window checks in the shared `ab()` wrapper, not only at the start of each target. A scan or verification sweep can outlast a gate change, so every lane browser invocation must re-check the gates. Enforce any run-specific no-new-target cutoff separately before selecting the next target.
- Keep reactions verification card-local: match the normalized author and normalized actual pre-click body inside the same bounded ancestor carrying `Max Petrusenko likes this`. A body match anywhere in the combined history blob does not prove author identity.

## Content rules
- Like only: AI, engineering, hiring/jobs, startups, connection-authored posts. Skip: politics, tragedy, ads/promoted, controversy, adult/hateful, non-topical, staffing spam, already-liked, and the run's already-liked key list.
- Nothing written may contain: contact details, links, hashtags, emojis, em dashes.

## Run pattern
- Reuse the previous run's dir: copy `ab_lib.sh`, `collect.js`, `li.py`, `batch.py` into a new `likes-run-<YYYYMMDD-HHMM>/`, `sed` the dated path inside `li.py`/`batch.py`, then `scan.py` (sort Recent + 22 scroll steps) -> pick targets -> `batch.py <start> <count>` in chunks of 4 (~45 s per like). Pass `headline=t.get("headline")` from `batch.py` so the Notion report has titles.
- 2-3 likes per execute_code call (~60-70 s each: find 2-22 scroll steps, verify usually succeeds on check 2) to stay under the 5-min call budget; append each result to a run log as you go.
- **`/feed` -> `/login` can be a TRANSIENT gate, not expiry.** Oct 24 2026: the nightly self-heal sweep reported chrome-work (CDP 9334) expired at 02:50 EDT, but a fresh CDP tab at 03:12 loaded the real feed (`Feed | LinkedIn`, 0 notifications, 14 suggestions, no login form). Before recording a blocker or asking Max to re-auth, retry `/feed/` once in a NEW tab after ~60s and confirm `#username` / `form.login__form` is actually present; only a persistent `/authwall` on `/in/me` proves expiry. Cross-lane note: 100+ stale CDP targets make the authwall more likely on the first hit.
