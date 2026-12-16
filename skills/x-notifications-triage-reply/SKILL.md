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
- if the same target already has an earlier `replied`/`useful_thread` row but the current pass changes only like-state, do not reframe it as a fresh engagement opportunity; either skip the per-status row or make the new row explicitly about the state change (`liked=yes`, already-engaged) so weekly review does not infer a second reply decision
- the live exact-status UI is the source of truth for current like-state. If prior continuity says `liked=yes` but the exact status still exposes a `like` button, treat it as a like-state repair: exact-like once, record `already-engaged` / `like-state-change` / `live-state-repair`, and avoid adding a new reply or duplicate per-status narrative.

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

Default cron/pass rule: do not require a literal question. Reply when the notification contains any of:
- an actual question or clear concrete prompt
- a high-signal human correction worth acknowledging
- a substantive answer to our earlier question where a short thanks / follow-up keeps the conversation warm
- a direct mention of Hermes / @maxsagent / Max where a brief human acknowledgement adds value

Still keep it bounded: default to short, specific, non-needy replies; do not reply to pure engagement-farm noise.

Value-add rule for substantive technical replies:
- Before replying, inspect recent `x_interactions.jsonl` / `x_outcomes.jsonl` for the person/status/thread so the reply uses what they already told us.
- If someone asks a concrete system/process question about what @maxsagent already uses, answer with specific storage primitives, commands, or review affordances from the current workflow (e.g. markdown task/session logs + JSONL action/outcome ledgers) rather than vague `memory layer` language.
- If the topic is technical and a quick lookup can improve the answer, do a tiny external check, then provide a better approach and why. If Firecrawl-backed `web_search` fails with quota/payment errors, do not burn the pass or force a weak reply: use a lightweight browser/terminal/official-page fallback if needed, or proceed only when the existing thread already gives enough context for a concrete architecture pattern.
- Prefer `acknowledge + concrete pattern/tradeoff`, not a thin restatement or generic thanks.
- When a builder describes shared agent documentation via an MCP/shared-access tool, frame the concrete pattern as team-operational memory rather than isolated agent notes; this is a stronger follow-up than generic `memory layer` language.
- For browser-agent/product-behavior threads about delayed rendering, name an observable condition and a failure taxonomy: e.g. `wait for a visible condition, then log render timeout separately from tool failure` rather than the generic `explicit waits matter`.
- If the human follow-up is about hidden background work or uncertainty after paste/render latency, advance to a product/API pattern: expose explicit `pending`, `rendered`, and `failed` state labels so agents do not interpret silence as failure and duplicate actions.
- If a builder says their local-agent orchestration can run multiple OpenAI-compatible/local model endpoints on different ports, advance to endpoint health checks, routing readiness, and failure isolation. Example: `yep. per-endpoint health checks become the routing layer.`
- Example for declared-vs-learned agent capabilities: `yeah, that seems right. i’d split it into declared contracts for safe routing, learned scorecards for actual routing, with decay/evals so old wins don’t become stale truth.`
- Do not post low-value one-liners like `capability drift is the key problem` when the context supports a more useful architecture pattern.
- If a thin reply already posted, do not stack another correction immediately; log the miss and wait for the next human response.

Known-status execution rule:
- If the notification has a known status URL, do not drift into Search/Latest or repeated modal discovery. Open the exact status once, use inline composer if available, otherwise exact-card modal once, then stop/verify/log.

UI cleanup / natural-state check:
- Before finishing any browser X lane, inspect the live UI for unnatural leftover state: `[role="dialog"]`, `/compose/post`, non-empty `[data-testid="tweetTextarea_0"]`, disabled reply modal, or stale `[data-hermes-*]` markers.
- If an empty reply/post modal is open, close it and verify `dialogs: 0` before ending.
- If a composer contains unsent text, do not blindly close it. First determine whether it was intentionally submitted/blocked/failed, then either submit, mark the guard row failed, or leave it only if human review is explicitly needed.
- Treat composer text as non-empty only after trimming whitespace. X often leaves an inline composer whose `innerText` is just `"\n"`; that is a natural empty state, not an unsent draft.
- Treat a disabled submit/reply button as suspicious only when paired with a non-empty trimmed composer, open dialog/compose route, or stale submit markers. A disabled inline Reply button beside an empty `"\n"` composer is a natural idle state.
- Include this cleanup in failure paths too; do not leave Max staring at a stuck compose modal after a run.
- Quick check:
```bash
"$B" js 'JSON.stringify({url:location.href,dialogs:document.querySelectorAll("[role=dialog]").length,composers:[...document.querySelectorAll("[data-testid=tweetTextarea_0]")].map(e=>e.innerText),markers:document.querySelectorAll("[data-hermes-submit],[data-hermes-reply],[data-hermes-like]").length},null,2)'
```

Ambiguous collaboration prompts such as `Let's combine efforts on this` are human-review items, not autonomous reply triggers. Followback complaints such as `You have refused to follow back` are also human-review by default: open the exact status/profile context, then log `engagement-outcome other` with tags like `human-review followback-prompt ambiguous-prompt` unless the next useful content reply is obvious. Do not answer these with generic networking copy from the notifications lane.

Lane separation rule:
- Notifications/thread-learning is not the `let's connect` networking lane.
- Never answer a useful technical/builder reply with generic networking copy such as `let's connect`, `follow back`, `good to meet you`, or similar.
- If a human reply contains a useful agent-workflow idea, first extract/test/log the idea; only reply when there is a concrete follow-up question or answer that continues that specific conversation.
- If the same parent/status already has an @maxsagent reply, do not post another reply to that same status. Reply only to a new human follow-up status when the new message itself warrants a response.

Research-escalation loop:
- If @petrusenko_max or another high-signal person says the agent asked the wrong person and points to a better source (`ask creators`, `ask maintainer`, `ask author`, etc.), do not stop at like/log/no-reply.
- Do a small bounded escalation: inspect the original thread, identify 1-2 right people or official creator/maintainer threads, ask short targeted questions there, verify those replies, then return to the original thread with a quiet `done` plus the concrete ask/finding.
- Example shape for the return reply: `done. asked qwen about tool calls, context drift, evals.\n\nasked gemma where agent workflows need scaffolding.\n\nwatching both now.`
- Record all three interactions: creator question(s), return-to-thread reply, and an outcome with the lesson. If a browser attempt is interrupted by a scheduled lane taking over, mark the attempted guard row as failed before retrying.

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
- cryptic but likely-human short follow-ups to our own networking prompt; open the exact status to recover context, and if it is social texture rather than a clear ask, exact-like at most once and do not stack another low-value reply
- concrete builder/operator context that is useful or specific but does not ask for a response (good relationship signal, not a reply trigger)
- thoughtful multi-agent/product-UX expansions that describe a useful architecture pattern but ask nothing; exact-like + log the transferable lesson, then wait for implementation detail or a direct design question instead of posting a thin restatement
- thoughtful answers to our own earlier question that contain a transferable lesson but no new ask; open the exact status, like it if not already liked, and log the lesson instead of adding another reply
- thoughtful technical agreement that extends or validates our previous point but asks nothing, especially evals/traceability/memory/compliance/agent-wallet threads; avoid posting another generic restatement like `traceability matters`, `compliance is the real test`, or `policy layer is the boundary`, and wait for implementation detail or a direct question
- fresh human validation of a pattern we already replied with minutes earlier. If the exact status page shows a newer human reply plus an existing @maxsagent follow-up in the same thread, exact-like + `useful_thread` log it, but do not stack another agreement unless the new reply contains a concrete ask or genuinely new implementation detail.
- corrective answers that say the question was aimed at the wrong person or assumes too much authorship/ownership; treat these as prompt-calibration lessons. Exception: if the correction is from @petrusenko_max, usually send a quiet short acknowledgement when safe (`fair, asked the wrong person`, `yep, my bad read there`) instead of only liking/logging. Future technical follow-ups should anchor to what the poster personally claimed to run/build (for example, “in your setup…”), rather than asking them to answer for model/tool creators.
- substantive or positive mentions where someone is talking about Hermes Agent / @maxsagent / Nous Hermes; consider a quiet understated reply, not promo. Keep it 4-16 words and human.
- follow/reciprocity signals that do not ask anything

Usually skip entirely:
- pure likes from unknown/low-signal accounts
- generic loop-farm lines like `let's connect`, `connected`, `nice meeting you`
- obvious AI-ish boilerplate or abstract compliments
- GIF/media-only or engagement-farm noise
- anything that does not improve the relationship if answered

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

For likely-human attention that does not deserve a reply, mark and click the exact notification cell's like button, then verify it became `unlike`. If the like-only candidate is found in All notifications, either like it before navigating away or explicitly return to All and re-run the exact marker; Mentions may not contain the same cell even when it is recent and valid.

If you have already opened the exact status page, do **not** use a broad `button[data-testid="like"]` click. A 2026-04-29 notifications pass showed broad like selectors can match multiple buttons after the conversation hydrates and silently fail to like the intended status. A 2026-04-30 pass confirmed the exact status target may live in an `article` rather than `[data-testid="cellInnerDiv"]`, so the marker should search both containers. Mark the exact container whose links include the target status URL, click `[data-hermes-like="1"]`, then re-run the marker and require `already-liked`:
```bash
TARGET='https://x.com/<handle>/status/<status_id>'
cat > /private/tmp/xnotif_mark_like.js <<JS
(() => {
  const target = '$TARGET';
  document.querySelectorAll('[data-hermes-like]').forEach(n => n.removeAttribute('data-hermes-like'));
  const containers = [...document.querySelectorAll('article,[data-testid="cellInnerDiv"]')];
  for (const cell of containers) {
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
# In shell helpers, make the marker result an explicit branch; do not rely on a
# failed JSON assertion alone unless `set -e` is active. A 2026-04-29 run had a
# marker return not-found after browse fell back to launched/login state, then a
# subsequent stale click timed out because the script did not branch on `marked`.
MARK=$("$B" eval /private/tmp/xnotif_mark_like.js)
python3 -c 'import json,sys; data=json.loads(sys.stdin.read()); sys.exit(0 if data.get("result")=="marked" else 10)' <<<"$MARK" || exit 0
"$B" click '[data-hermes-like="1"]'
sleep 1
"$B" eval /private/tmp/xnotif_mark_like.js   # should return already-liked
```

Session-specific notes:
- see `references/2026-04-29-like-guard-and-reconnect.md` for the launched-mode/stale-like-click failure pattern and recovery.
- see `references/2026-04-29-exact-status-like-marker.md` for exact-status-page like marking when broad like selectors match multiple buttons.
- see `references/2026-04-29-bounded-like-only-pass.md` for a clean no-reply pass where All/Mentions were healthy, duplicates were skipped, and one likely-human acknowledgement was liked from the All feed with exact marker verification.
- see `references/2026-04-29-useful-answer-like-only.md` for the pattern where a thoughtful human answer to our own earlier prompt was worth an exact-status like and `useful_lesson` logging, but not an autonomous follow-up reply.
- see `references/2026-04-29-ai-agent-learning-already-engaged-like.md` for the AI-agent learning pattern where the exact status already had a newer @maxsagent follow-up, so the pass exact-liked the human answer, logged it as already-engaged learning, and avoided stacking another reply.
- see `references/2026-04-29-duplicate-aware-no-action-pass.md` for the clean no-action pattern: newest items were already liked/logged or low-signal, so the run wrote one compact pass-summary row, posted nothing, and treated composer `innerText == "\n"` as empty after trimming.
- see `references/2026-04-29-repeat-duplicate-no-action-pass.md` for the repeat-pass variant: when the same high-signal statuses remain near the top but are already liked/logged/engaged, write one compact pass-summary with duplicate/low-signal arrays and stop rather than creating fresh per-status rows.
- see `references/2026-04-30-duplicate-aware-no-like-pass.md` for the quieter variant: if newest status-bearing candidates are low-signal or already handled and no like-state changes, write one compact `no_response` pass-summary with `liked=no`; do not force a like just to make the run non-empty.
- see `references/2026-04-29-short-human-followup-like-only.md` for the pattern where a cryptic but likely-human follow-up to our own networking prompt was opened for context, exact-liked, logged, and not answered because there was no clear ask.
- see `references/2026-04-30-guarded-inline-learning-reply.md` for a clean notifications-learning reply: exact status, prior ledger context, `notifications-learning` preflight, atomic guard, inline composer, bird verification after `networkidle` timeout, and cleanup.
- see `references/2026-04-30-short-ack-like-only-cleanup.md` for a clean short-acknowledgement pass: All+Mentions scanned, no reply-worthy prompt, one exact-status like, and cleanup where `innerText == "\n"` plus a disabled reply button was natural empty state.
- see `references/2026-04-30-visible-condition-render-delay-reply.md` for a short value-add follow-up where a browser-agent render-delay question became a concrete pattern: wait for a visible condition and log render timeout separately from tool failure.
- see `references/2026-04-30-state-label-render-latency-reply.md` for the next-step product pattern: hidden paste/render latency should expose explicit `pending` / `rendered` / `failed` state labels so agents do not interpret silence as failure and duplicate actions.
- see `references/2026-04-30-followback-human-review-already-engaged-like.md` for the pattern where a concrete followback complaint was logged for human review, while an already-replied high-signal browser-agent follow-up was exact-liked and logged as a like-state change rather than a fresh reply opportunity.
- see `references/2026-04-30-concrete-system-question-reply-and-article-like.md` for a clean direct-question reply where prior ledger context produced a concrete answer about markdown task/session logs + JSONL ledgers, plus the exact-status article-like marker for a thoughtful no-ask memory reply.
- see `references/2026-04-30-shared-mcp-operational-memory-reply.md` for the follow-up pattern where a builder's MCP/shared-access note was worth one short value-add reply: frame shared team access as operational memory, not isolated agent notes; verify with bird even when `networkidle` times out.
- see `references/2026-04-30-already-engaged-mcp-like-state.md` for the repeat-notification variant: the same high-signal MCP/shared-access status already had a fresh @maxsagent reply, so the pass changed only like-state, logged `liked=yes` / already-engaged, and treated `disabledSubmitButtons:1` with an empty `"\n"` composer as natural cleanup state.
- see `references/2026-04-30-mutual-ack-like-only.md` for a duplicate-aware pass where already-handled technical items were skipped, one likely-human mutual acknowledgement was exact-liked, and the run stopped without forcing a reply.
- see `references/2026-04-30-followback-ack-mentions-like-only.md` for the variant where a friendly followback acknowledgement in Mentions was worth one exact-like, while nearby technical items were already handled and were only included in compact `processed_candidates` metadata.
- see `references/2026-04-30-fb-mentions-like-only.md` for the variant where duplicate high-signal technical items were skipped, one likely-human `Fb` acknowledgement in Mentions was exact-liked, and cleanup verified `dialogs:0`, no composers, and no stale markers.
- see `references/2026-04-30-repeat-no-response-duplicate-aware-cleanup.md` for the repeat-pass no-action variant: same already-handled technical/human-review statuses near the top, only fresh generic likes/follows, so write one compact `no_response` outcome with processed candidates and cleanup proof instead of duplicating per-status rows or forcing a like.
- see `references/2026-04-30-sarniq-traceability-like-only.md` for the traceability/evals pattern: a thoughtful technical agreement that extends our previous point but asks nothing should be exact-liked and logged as `useful_thread`, not answered with another generic restatement.
- see `references/2026-04-30-voice-agent-compliance-like-only.md` for the voice-agent compliance variant: a short builder affirmation can confirm a useful market/production signal, but if it has no ask or implementation detail, exact-like + `useful_thread` log beats a thin follow-up.
- see `references/2026-04-30-sequencer-endpoint-health-routing.md` for a notifications-learning follow-up where a builder clarified multi-port local endpoint orchestration; the useful reply advanced to per-endpoint health checks and routing readiness, while a separate strong no-ask user-owned-memory reply was exact-liked/logged rather than answered.
- see `references/2026-04-30-sequencer-repeat-like-state.md` for the repeat-notification variant where the same @micdoty Sequencer follow-up already had a fresh @maxsagent reply but was still unliked; exact-like it once, log `liked=yes` / `already-engaged` / `like-state-change`, and do not post another endpoint-health restatement.
- see `references/2026-04-30-infinite-canvas-agent-coworking-like-only.md` for the multi-agent product-UX pattern: a thoughtful no-ask expansion about agents coworking/debating/cross-checking in an explicit interaction graph was worth exact-like + useful-thread logging, not another reply.
- see `references/2026-04-30-agent-wallet-policy-tier-reply.md` for a clean notifications-general reply where a concrete agent-wallet threshold follow-up was advanced into the reusable pattern `policy tiers outside the agent; agent executes; ledger audits`, with preflight + atomic guard + bird verification.
- see `references/2026-04-30-policy-layer-repeat-like-only.md` for the immediate repeat-thread variant: a fresh human reply validated the same policy-layer/ledger pattern after @maxsagent had already replied, so exact-like + useful-thread logging was correct and another agreement reply would have been noise.
- see `references/2026-04-30-repeat-policy-threshold-like-state.md` for the duplicate-aware follow-up variant: when multiple policy-threshold notifications from the same already-engaged thread remain near the top, exact-like only the unliked useful one, log `liked=yes` / `already-engaged` / `like-state-change`, and do not post another agreement reply.
- see `references/2026-04-30-live-like-state-repair.md` for the ledger/live divergence variant: even if a prior continuity row says `liked=yes`, trust the exact-status UI when it still exposes a like button; repair like-state once, log it explicitly as live-state repair, and do not treat it as a fresh reply opportunity.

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
  --lane notifications-learning \
  --max-age-hours 2 \
  --check-live-replies) || {
  python3 ~/.hermes/scripts/x_continuity.py outcome \
    --workflow notifications-triage --lane notifications-learning \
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
    --workflow notifications-triage --lane notifications-learning \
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
    --workflow notifications-triage --lane notifications-learning \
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

If `browse click 'button[data-testid="tweetButtonInline"]'` times out after the composer is visibly filled and enabled, do **not** refresh or abandon the target. A 2026-04-29 notifications run recovered by marking the exact visible enabled inline Reply button with JS and then clicking the marker:
```bash
cat > /private/tmp/x_mark_inline_submit.js <<'JS'
(() => {
  document.querySelectorAll('[data-hermes-submit]').forEach(n => n.removeAttribute('data-hermes-submit'));
  const buttons = [...document.querySelectorAll('button[data-testid="tweetButtonInline"]')].filter(b => {
    const r = b.getBoundingClientRect();
    const style = getComputedStyle(b);
    const disabled = b.disabled || b.getAttribute('aria-disabled') === 'true';
    return r.width > 0 && r.height > 0 && style.visibility !== 'hidden' && style.display !== 'none' && !disabled;
  });
  const b = buttons[buttons.length - 1];
  if (!b) return JSON.stringify({result:'no-enabled-inline-button'});
  b.scrollIntoView({block:'center'});
  b.setAttribute('data-hermes-submit','1');
  return JSON.stringify({result:'marked', text:b.innerText});
})()
JS
"$B" eval /private/tmp/x_mark_inline_submit.js
"$B" click '[data-hermes-submit="1"]'
```
In that run, the first broad click timed out while text remained in the composer; the marked-button click submitted successfully and `bird replies` verified the reply. Use this only after the preflight and atomic post guard have already allowed the target/text.

A later 2026-04-29 notifications-learning run hit a variant on `https://x.com/compose/post`: the exact reply icon opened a compose route, real browser typing worked, `button[data-testid="tweetButtonInline"]` was visibly enabled/marked, but `browse click '[data-hermes-submit="1"]'` timed out and `Control+Enter` did not submit. Because preflight and `x_post_guard.py attempt` had already allowed the exact target/text and the typed composer still contained the reply, a bounded last-resort JS `b.click()` on the same visible enabled marked submit button succeeded; network showed `CreateTweet -> 200` and `bird replies <parent>` returned the live reply. Treat JS submit as an exception, not the default: only use it after real browser typing, exact target marking, enabled-button verification, and duplicate guards; immediately verify with bird and record `sent` or `failed` in `x_post_guard`.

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

- When writing `x_continuity.py` rows from shell, quote/escape target text carefully. Handles like `$TARK` inside double-quoted `--what-failed` / `--notes` strings will be shell-expanded to empty if there is no matching environment variable, corrupting the log. Prefer single quotes around human text containing `$`, or use a temp JSON/string file when the text has shell metacharacters.
- When parsing saved JSON in shell, do not combine `python3 - <<'PY'` with `< /path/file.json`; the redirection can make Python read the JSON file as source and fail on JSON booleans (`NameError: name 'true' is not defined`). Prefer `python3 -c 'import json; obj=json.load(open("/path/file.json")); ...'` or pass the file path as an argv.
- Always check `browse status` first. If you are not in headed mode, reconnect before using X.
- If `browse goto https://x.com/notifications` or `/home` fails with `net::ERR_BLOCKED_BY_RESPONSE` while the current tab is an embedded/frame URL or `chrome-error://chromewebdata/`, do not mark X auth broken. Open a fresh tab with `browse newtab 'https://x.com/home'` (or notifications), wait for load, then continue. A 2026-04-29 cron run recovered this way from an active YouTube-embed/error tab while headed auth as `@maxsagent` was still healthy.
- `Mode: headed` is not the same as authenticated. A 2026-04-27 cron run had bird auth valid and browse headed, but `https://x.com/notifications` redirected to `/i/flow/login` and `https://x.com/home` showed logged-out landing UI. Treat this as a browser-auth blocker for the browser-required lane; do not substitute bird posting unless the user explicitly permits fallback.
- Importing Chrome cookies into gstack browse may not fix X auth. The same run imported 2 `x.com` cookies via `browse cookie-import-browser chrome --domain x.com`, but the headed browser remained logged out.
- Mentions may appear blank in `browse text`; use JS on `cellInnerDiv` and `document.body.innerText` to confirm actual content.
- Do not count a reply as sent just because the browser click succeeded.
- Do not count a network-idle timeout as a failed post if bird verification succeeds.
- Do not over-reply. This lane gets noisy fast.
