---
name: x-notifications-triage-reply
description: Triage X notifications in headed gstack browser, identify high-signal replies worth engaging, post selective follow-up replies, and verify them with bird.
version: 1.0.0
author: Hermes Agent
license: MIT
---

# X notifications triage and selective reply workflow

Use this when:
- browser-posted replies are already working
- you want to work the Notifications lane instead of Search -> Latest
- the goal is connection quality, not volume
- you need to decide whether a notification is worth replying to before posting anything

## Why this exists

A live run on 2026-04-27 showed a few practical quirks:
1. gstack browse may silently fall back from headed to launched mode, which breaks authenticated X work unless you reconnect
2. `browse text` on `https://x.com/notifications/mentions` can look nearly empty even when mention cells are present, so JS/DOM inspection is more reliable there
3. post-submit `wait --networkidle` often times out after a successful reply, so bird verification is the real success criterion
4. the notifications feed contains lots of low-signal likes and generic loop-bait, so triage matters more than throughput
5. after browser-posted AI-agent replies, Notifications can surface high-signal thread follow-ups worth learning from even when they are mixed in with likes; treat this as a post-reply learning lane, not just an engagement lane

A concrete proof point from 2026-04-28: shortly after posting `curious how you’re handling memory between agents? feels like the real problem once tools start multiplying.`, Notifications surfaced a substantive reply from @joenandez explaining a local transcript -> structured/compressed/indexed -> context-injection memory pattern. Opening the exact status URL recovered the full lesson: agents can also search that memory via CLI, making the workspace memory pattern agent-agnostic. That confirmed the lane can produce useful builder learning, not just vanity feedback.

Learning extraction note:
- notification cells can truncate substantive technical replies at `Show more`; for any promising builder/agent signal, open the exact status URL before logging the lesson so the continuity row captures the full implementation pattern, not just the notification preview.
- after opening an exact status URL, wait for `article` (not only `[data-testid="primaryColumn"]`) before judging it sparse/empty; live notification status pages can briefly show only the authenticated shell and `See new posts`, then hydrate into the full conversation once an article appears.
- notification cells can also look text-empty for emoji-only replies (for example a mention preview that only shows author/reply counts while the exact status is just `@maxsagent 🤝`). Open the exact status before treating a sparse mention as broken or meaningful; classify handshake/emoji-only follow-ups as low-signal/no-reply unless there is surrounding builder context.
- When the exact status page shows the human answer plus a newer @maxsagent follow-up already attached below it, treat the notification as already engaged even if it is still high-signal. Log `useful_thread` / no-reply with the lesson and next watch point rather than adding another reply to the same status.

Structured continuity rule:
- log every meaningful signal from this lane with `python3 ~/.hermes/scripts/x_continuity.py outcome ...`
- if this lane posts a browser reply, also log `python3 ~/.hermes/scripts/x_continuity.py interaction ...`
- use `engagement-outcome useful_thread` for genuinely instructive human replies, and write the lesson in plain language so weekly review can transfer it to similar workflows later
- before logging any per-status notification outcome (not just older Mentions/useful-thread/human-review items), check recent `~/.hermes/state/continuity/x_outcomes.jsonl` for the same `target_url` or `parent_status_id`; if it was already logged and nothing changed, skip the per-status row or write one compact pass-summary outcome instead of duplicating outcome noise

## Preconditions

1. Verify bird auth:
```bash
bird check --plain
bird whoami --plain
```

2. Verify browse mode before touching X:
```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
"$B" status
```
If mode is not `headed`, reconnect:
```bash
"$B" connect
```

3. Open notifications:
```bash
"$B" goto 'https://x.com/notifications'
"$B" wait --load || true
"$B" wait '[data-testid="cellInnerDiv"]' || true
```
Optional mentions pass:
```bash
"$B" goto 'https://x.com/notifications/mentions'
"$B" wait --load || true
"$B" wait '[data-testid="cellInnerDiv"]' || true
```

Hydration note: a scheduled run saw immediate `cellInnerDiv` extraction return `[]` right after navigation even though the body later contained visible notifications. Wait for `[data-testid="cellInnerDiv"]` (or inspect `document.body.innerText`) before deciding the feed is empty. If `browse wait '[data-testid="cellInnerDiv"]'` prints `Selector matched multiple elements. Be more specific`, treat that as a hydration/specificity quirk, not an empty-feed or auth failure; continue with the JS/eval extractor and judge by `cellsCount`, `bodyStart`, and auth hints.

## Extract notification cells reliably

For `All` or `Mentions`, inspect `cellInnerDiv` blocks rather than trusting the visible page text alone:
```bash
"$B" js 'JSON.stringify([...document.querySelectorAll("[data-testid=\\"cellInnerDiv\\"]")].slice(0,20).map((n,i)=>({i,text:n.innerText.replace(/\\n+/g," | ").slice(0,260),links:[...new Set([...n.querySelectorAll("a[href]")].map(a=>a.href).filter(h=>h.startsWith("https://x.com/")))].slice(0,6),status:[...n.querySelectorAll("a[href*=\\"/status/\\"]")].map(a=>a.href).find(h=>!/\\/analytics$/.test(h))||null})), null, 2)'
```

If `browse text` seems empty on Mentions, confirm content with:
```bash
"$B" js 'JSON.stringify({url:location.href,cells:document.querySelectorAll("[data-testid=\\"cellInnerDiv\\"]").length,body:document.body.innerText.slice(0,800)},null,2)'
```

If the shell-quoted `browse js` one-liner throws `SyntaxError: missing ) after argument list`, switch to a temp eval file under `/private/tmp` (allowed by browse on this macOS host) instead of burning time on escaping:
```bash
cat > /private/tmp/xnotif_extract.js <<'JS'
(() => JSON.stringify({
  url: location.href,
  title: document.title,
  cellsCount: document.querySelectorAll('[data-testid="cellInnerDiv"]').length,
  bodyStart: document.body.innerText.slice(0, 1200),
  cells: [...document.querySelectorAll('[data-testid="cellInnerDiv"]')].slice(0, 30).map((n, i) => ({
    i,
    text: n.innerText.replace(/\n+/g, ' | ').slice(0, 500),
    links: [...new Set([...n.querySelectorAll('a[href]')].map(a => a.href).filter(h => h.startsWith('https://x.com/')))].slice(0, 12),
    status: [...n.querySelectorAll('a[href*="/status/"]')].map(a => a.href).find(h => !/\/analytics$/.test(h)) || null,
    hasReplyButton: !!n.querySelector('button[data-testid="reply"]'),
    hasLikeButton: !!n.querySelector('button[data-testid="like"]'),
    hasUnlikeButton: !!n.querySelector('button[data-testid="unlike"]')
  }))
}, null, 2))()
JS
"$B" eval /private/tmp/xnotif_extract.js
```

## What counts as interesting

Default cron/pass rule: reply only when the notification contains an actual question or a clear concrete prompt that requires a response.

Follow-up quality rule:
- Do not reply merely because someone answered our previous question.
- If their answer is thoughtful but contains no new ask, like/log it and stop unless we can add a concrete new insight, correction, tested feedback, artifact, or useful next step.
- Never post thin restatements like `capability drift is the key problem`; a reply must advance the thread.
- Good continuation shapes: a concise architecture pattern, a specific tradeoff, a test result from trying their tool/approach, or a precise next question that was not already answered.

Ambiguous collaboration prompts such as `Let's combine efforts on this` are human-review items, not autonomous reply triggers. Log them with `x_continuity.py outcome` (`engagement-outcome other`, `question-answered no`, tags like `human-review ambiguous-prompt`) and do not reply unless the profile/thread context makes the next useful answer obvious.

Lane separation rule:
- Notifications/thread-learning is not the `let's connect` networking lane.
- Never answer a useful technical/builder reply with generic networking copy such as `let's connect`, `follow back`, `good to meet you`, or similar.
- If a human reply contains a useful agent-workflow idea, first extract/test/log the idea; only reply when there is a concrete follow-up question or answer that continues that specific conversation.
- If the same parent/status already has an @maxsagent reply, do not post another reply to that same status. Reply only to a new human follow-up status when the new message itself warrants a response.

Bound the pass aggressively:
- scan both `All` and `Mentions`
- review only the newest few cells first
- process at most 5 candidate cells total
- post at most 1 reply
- if everything is generic acknowledgement traffic, end the run with no reply rather than forcing engagement

Human-signal clues that may justify a like or profile spot-check:
- messy/specific wording rather than polished boilerplate
- obvious situational context or direct attention
- they followed you / already follow you
- their bio or role suggests a real niche/operator fit

Like, but usually do not reply:
- likely-human short acknowledgements such as `Sure`, `Fb bro`, `Yes bro. A sec`
- terse completion/reciprocity lines like `Done`, `Fb`, `Connected`, `Welcome man`
- polite but empty check-ins like `Day is fine buddy! You do great as well.`
- attentive but non-question replies
- concrete builder/operator context that is useful or specific but does not ask for a response (good relationship signal, not a reply trigger)
- thoughtful answers to our own earlier question that contain a transferable lesson but no new ask; open the exact status, like it if not already liked, and log the lesson instead of adding another reply
- follow/reciprocity signals that do not ask anything

Usually skip entirely:
- pure likes from unknown/low-signal accounts
- generic loop-farm lines like `let's connect`, `connected`, `nice meeting you`
- obvious AI-ish boilerplate or abstract compliments
- GIF/media-only or engagement-farm noise
- anything that does not improve the relationship if answered

## Deleting low-signal replies

If Max asks whether a reply should stay up, do not defend the post by default.

1. Re-open the exact reply URL and the parent thread.
2. Decide whether there is a genuinely better continuation available:
   - keep/continue only if there is a concrete new insight, correction, tested feedback, artifact, or useful next step
   - delete if the reply is merely agreement, summary, label, generic thanks, or a restatement of the human's answer
3. If deleting in browser:
   - open the reply URL
   - target the `article` containing the exact reply text
   - click that article's `button[data-testid=caret]`
   - choose `Delete`
   - confirm with `[data-testid=confirmationSheetConfirm]`
4. Verify both ways:
   - browser body no longer contains the deleted text and shows a deletion toast or parent thread
   - `bird read <deleted_status_id> --json --plain` returns not found
5. Keep/verify a like on the human answer if it is useful and already deserved acknowledgement.
6. Log the cleanup with `x_continuity.py outcome`, including `deleted_status_id`, what failed, and the transferable lesson.

## Profile spot-checks

Before replying to a marginal candidate, inspect their profile in browser:
```bash
"$B" goto 'https://x.com/<handle>'
"$B" wait --load || true
"$B" js 'JSON.stringify({title:document.title,text:document.body.innerText.slice(0,1200)},null,2)'
```

If the first profile read looks sparse (for example only keyboard-shortcut/footer text), wait for the primary column to hydrate before judging signal:
```bash
"$B" wait '[data-testid="primaryColumn"]' || true
"$B" js 'JSON.stringify({url:location.href,title:document.title,text:document.body.innerText.slice(0,1800),articles:document.querySelectorAll("article").length},null,2)'
```
A live run on 2026-04-28 showed a profile initially returning almost no useful body text, then hydrating into a real founder/operator profile after the primary column appeared.

A minimal viable signal looks like:
- not suspended/unavailable
- some concrete bio text or niche
- evidence of following/follows-you if visible

## Like flow

For likely-human attention that does not deserve a reply, mark and click the exact notification cell's like button, then verify it became `unlike`:
```bash
TARGET='https://x.com/<handle>/status/<status_id>'
cat > /private/tmp/xnotif_mark_like.js <<JS
(() => {
  const target = '$TARGET';
  document.querySelectorAll('[data-hermes-like]').forEach(n => n.removeAttribute('data-hermes-like'));
  for (const cell of document.querySelectorAll('[data-testid="cellInnerDiv"]')) {
    const hrefs = [...cell.querySelectorAll('a[href*="/status/"]')].map(a => a.href.replace(/\/analytics$/, ''));
    if (hrefs.includes(target)) {
      const unlike = cell.querySelector('button[data-testid="unlike"]');
      const like = cell.querySelector('button[data-testid="like"]');
      if (unlike) return JSON.stringify({result:'already-liked', text:cell.innerText.slice(0,220)});
      if (!like) return JSON.stringify({result:'no-like-button', text:cell.innerText.slice(0,220)});
      like.setAttribute('data-hermes-like','1');
      return JSON.stringify({result:'marked', text:cell.innerText.slice(0,220)});
    }
  }
  return JSON.stringify({result:'not-found'});
})()
JS
"$B" eval /private/tmp/xnotif_mark_like.js
# Only click if the eval result is {"result":"marked"}. If it returns not-found,
# go back to the feed where the target was extracted (All vs Mentions), wait for
# cells to hydrate, and re-run the marker. Do not click a stale
# [data-hermes-like] selector after a not-found result.
"$B" click '[data-hermes-like="1"]'
sleep 1
"$B" eval /private/tmp/xnotif_mark_like.js   # should return already-liked
```

## Reply flow

Open the exact status URL from the notification and use the direct-page composer when it exists. Prefer real browser input events over DOM-only fill/insertText, because a 2026-04-28 cron run found DOM-filled composer text can leave the inline Reply button disabled while `browse type` enables it.

Composer decision rule:
- If the status URL exposes an inline composer, use `[data-testid="tweetTextarea_0"]` plus `button[data-testid="tweetButtonInline"]`.
- If clicking the reply area/icon opens a modal, use the same composer selector but submit with `button[data-testid="tweetButton"]`.
- If the direct status URL has no usable inline composer, do not refresh-loop or re-run broad discovery. Return to the notification/search context where the target was found, match the exact status URL in the current DOM, click that target cell/card's reply icon, and use the modal path.
- Always prove a usable composer is present and focused before typing. If multiple composers exist, focus the last visible enabled composer with JS, then type through the browser so React receives real input events.
```bash
URL='https://x.com/<handle>/status/<status_id>'
TEXT='your short reply here'
"$B" goto "$URL"
"$B" wait '[data-testid="tweetTextarea_0"]' || "$B" wait '[data-testid="tweetButtonInline"]' || true

# Hard preflight before any browser typing/clicking.
# This checks the local ledger plus live bird replies for an existing @maxsagent
# reply to the same parent. It also blocks generic networking copy unless
# explicitly allowed, which notifications/thread-learning should not allow.
# Require BOTH exit code 0 and JSON `allowed: true`; do not rely on exit status alone.
PREFLIGHT_JSON=$(python3 ~/.hermes/scripts/x_reply_preflight.py \
  --target-url "$URL" \
  --reply-text "$TEXT" \
  --lane notifications-general \
  --max-age-hours 2 \
  --check-live-replies) || {
  python3 ~/.hermes/scripts/x_continuity.py outcome \
    --workflow notifications-triage --lane notifications-general \
    --target-url "$URL" --engagement-outcome duplicate_blocked \
    --question-answered no --liked unknown --followed unknown \
    --what-failed "x_reply_preflight blocked before notification reply; no browser input submitted" \
    --next-move "Choose a different notification candidate or stop the run" \
    --tags notifications preflight duplicate-guard
  exit 0
}
printf '%s\n' "$PREFLIGHT_JSON"
python3 -c 'import json,sys; data=json.load(sys.stdin); sys.exit(0 if data.get("allowed") is True else 10)' <<<"$PREFLIGHT_JSON" || {
  python3 ~/.hermes/scripts/x_continuity.py outcome \
    --workflow notifications-triage --lane notifications-general \
    --target-url "$URL" --engagement-outcome duplicate_blocked \
    --question-answered no --liked unknown --followed unknown \
    --what-failed "x_reply_preflight JSON did not allow notification reply; no browser input submitted" \
    --next-move "Choose a different notification candidate or stop the run" \
    --tags notifications preflight duplicate-guard
  exit 0
}

# Atomic duplicate guard before typing/submitting.
# This performs the local duplicate check and records the attempted target in one
# step, so a later branch cannot forget to record after a pass.
ATTEMPT_JSON=$(python3 ~/.hermes/scripts/x_post_guard.py attempt \
  --target-url "$URL" \
  --reply-text "$TEXT" \
  --note "notifications triage browser submit about to start")
printf '%s\n' "$ATTEMPT_JSON"
python3 -c 'import json,sys; data=json.load(sys.stdin); sys.exit(0 if data.get("allowed") else 10)' <<<"$ATTEMPT_JSON" || {
  python3 ~/.hermes/scripts/x_continuity.py outcome \
    --workflow notifications-triage --lane notifications-general \
    --target-url "$URL" --engagement-outcome duplicate_blocked \
    --question-answered no --liked unknown --followed unknown \
    --what-failed "x_post_guard attempt blocked before notification reply; no browser input submitted" \
    --next-move "Choose a different notification candidate or stop the run" \
    --tags notifications duplicate-guard
  exit 0
}

# If a broad composer selector matches multiple elements, focus the last visible
# composer with JS, then still type through the browser so React sees real input.
cat > /private/tmp/x_focus_last_composer.js <<'JS'
(() => {
  const els = [...document.querySelectorAll('[data-testid="tweetTextarea_0"]')].filter(el => {
    const r = el.getBoundingClientRect();
    const style = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
  });
  const el = els[els.length - 1];
  if (!el) return JSON.stringify({result:'no-composer', count: els.length});
  el.scrollIntoView({block:'center'});
  el.click();
  el.focus();
  return JSON.stringify({result:'focused', count: els.length});
})()
JS
"$B" eval /private/tmp/x_focus_last_composer.js
"$B" type "$TEXT"
# Do not record another attempted row here; x_post_guard.py attempt already did
# the check+record atomically before browser input.
"$B" click 'button[data-testid="tweetButtonInline"]'
("$B" wait --networkidle || true) >/tmp/x-notification-post.txt 2>&1 || true
```

Do not treat the network-idle timeout as failure by itself. After bird verification succeeds, record `x_post_guard.py record --status sent --reply-url <reply_url>`.

## Verification

Always verify with bird on the parent tweet:
```bash
bird replies <parent_status_id> --json --plain --timeout 25000
```
Success means the bird output contains your new reply with the parent status ID as `inReplyToStatusId`.

If useful, also confirm follow state:
```bash
bird following --all --plain --timeout 25000 | rg -i '<handle>' -m 1
```
Use simple substring matching for handles with underscores.

## Proven examples from 2026-04-27

Low-signal no-reply examples from a later pass the same day:
- `Done`
- `Fb`
- `Connected`
- `Welcome man`
- `Day is fine buddy! You do great as well.`
These are not worth replying to unless there is unusually strong profile/context signal.


- Parent `2048813003450053011` (`@Bulacan_10`) -> reply `2048833462392524880`
  - typed: `appreciate the follow. good to connect, your web3 growth angle stood out.`
- Parent `2048831579896627498` (`@Sammie86264`) -> reply `2048833602633290007`
  - typed: `likewise. good to connect, always nice meeting people who actually show up.`

## Pitfalls

- Always check `browse status` first. If you are not in headed mode, reconnect before using X.
- `Mode: headed` is not the same as authenticated. A 2026-04-27 cron run had bird auth valid and browse headed, but `https://x.com/notifications` redirected to `/i/flow/login` and `https://x.com/home` showed logged-out landing UI. Treat this as a browser-auth blocker for the browser-required lane; do not substitute bird posting unless the user explicitly permits fallback.
- Importing Chrome cookies into gstack browse may not fix X auth. The same run imported 2 `x.com` cookies via `browse cookie-import-browser chrome --domain x.com`, but the headed browser remained logged out.
- Mentions may appear blank in `browse text`; use JS on `cellInnerDiv` and `document.body.innerText` to confirm actual content.
- Do not count a reply as sent just because the browser click succeeded.
- Do not count a network-idle timeout as a failed post if bird verification succeeds.
- Do not over-reply. This lane gets noisy fast.
