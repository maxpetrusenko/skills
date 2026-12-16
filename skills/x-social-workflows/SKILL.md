---
name: x-social-workflows
description: "Use when planning, drafting, triaging, posting, replying, or automating X/Twitter workflows for this user. Umbrella for headed-browser X lanes, bird fallback, notification triage, builder connection posts, hourly digest posting, and trending-repo posts."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, social-media, gstack, bird, posting]
    related_skills: [xurl]
---

# X Social Workflows

## Overview

This is the umbrella for the user's X/Twitter workflows. It consolidates several narrow session-derived skills into one class-level entry with labeled lanes and reference files for exact proven details.

Default principle: keep posting selective, verified, and user-aligned. Prefer authenticated headed gstack browser for live X interaction when the workflow depends on UI state. Use `bird` for verification, follows, and fallback queue/apply flows when appropriate.

## When to Use

- The user asks to post, reply, triage, scout, or draft content for X/Twitter.
- The task involves X notifications, Search → Latest reply loops, builder/founder connection posts, hourly digest posting, or trending/open-source repo posts.
- You need to verify X replies, follows, or posting state with browser plus `bird`.
- You are scheduling or deduping recurring X content.

Do not use for generic social-media strategy without X-specific execution, or for platform actions that violate the user's explicit approval requirements.

## Operating Defaults

1. Confirm the lane: notifications, search/reply, scout/review/apply, post-card, digest drip, or repo-curation.
2. Prefer headed gstack browser for authenticated live X actions.
3. Use `bird` to verify auth, posted replies, follow state, and fallback posting where the lane explicitly allows it.
4. Avoid stale DOM refs; match stable URLs or re-snapshot modals before clicking.
5. Keep a local dedupe ledger for scheduled/repeated posting lanes.
6. For replies, privilege connection quality over volume.
7. Format X copy with readable line breaks: one long thought should be split into short sentences on separate lines, not one dense paragraph. Keep it natural; do not add fake thread structure unless the content needs it.
8. In notification/thread follow-ups, use prior interaction history plus a tiny external check when useful; provide a concrete pattern/tradeoff instead of thin restatements or generic thanks.
8. Do not send a third/follow-up reply just because someone answered. If our previous question was answered and there is no concrete new insight, correction, artifact, tested feedback, or useful next step to add, like/stop instead. A reply must advance the thread, not merely restate the other person's point.
9. If Max flags a posted reply as low-signal, prefer cleanup over defensive continuation: inspect the thread, decide whether a genuinely better continuation exists, and if not delete the reply, verify deletion with browser + `bird read`, keep any appropriate like on the human answer, and log the lesson.
10. For known status URLs, do not drift into Search/Latest or repeated modal loops; open exact status, try inline composer, then one exact modal fallback, then verify/log/stop.
11. Before ending any browser X lane, check for unnatural leftover UI state: open compose/reply dialogs, `/compose/post`, unsent composer text, disabled submit buttons, or stale `data-hermes-*` markers. Close empty modals and verify `dialogs: 0`; do not leave browser stuck in a compose modal.
12. Verify side effects before claiming success.

## Auth and cookie-profile drift

Use this when X is logged in somewhere but headed gstack, Chrome, or `bird` disagrees about which account/profile is active.

1. Verify both surfaces independently:
   - `bird check --plain && bird whoami --plain`
   - `$B status; $B goto https://x.com/home; $B text | sed -n '1,80p'`
2. Cookie presence is not proof of usable auth. For X, verify Home/Profile/Post UI and the expected handle in page text.
3. Discover real Chrome profiles before importing cookies:
   ```bash
   python3 - <<'PY'
   import json, os
   base=os.path.expanduser('~/Library/Application Support/Google/Chrome')
   state=json.load(open(os.path.join(base,'Local State')))
   for prof,meta in sorted(state.get('profile',{}).get('info_cache',{}).items()):
       print(prof, meta.get('name'), meta.get('user_name'))
   PY
   ```
4. Modern Chrome on macOS may store cookie DBs at `<profile>/Cookies`, not `<profile>/Network/Cookies`. Inspect counts for `%x.com`, `%twitter.com`, and `%google.com` before assuming a profile is empty.
5. Prefer gstack's direct import for the authenticated source profile:
   ```bash
   $B cookie-import-browser chrome --domain .x.com --profile "Profile 2"
   $B cookie-import-browser chrome --domain .twitter.com --profile "Profile 2" || true
   ```
   Use `--all --profile ...` only when intentionally importing the whole source profile into gstack.
6. Do not trust raw SQLite cookie DB copies into gstack/Chromium on macOS. Chrome and Chromium can use different cookie encryption contexts, so `auth_token`/`ct0` rows may exist on disk but disappear or fail after a gstack restart. If this happens, re-run `cookie-import-browser` from the real Chrome profile, then verify with `$B cookies` and `$B text` on `https://x.com/home`.
7. If gstack has multiple visible Chromium profiles, remember `launchPersistentContext(userDataDir)` uses the user-data root's active/default profile for automation. Updating profile metadata is not enough; import cookies into the live gstack context and verify the exact handle in page text after restart.
8. Do not hand-create extra gstack Chromium profile directories (`Profile 1`, `Profile 2`) or clone Chrome profile dirs into `~/.gstack/chromium-profile`. Chrome's profile switcher expects a complete registry and half-created entries can make "Switch profile" report a broken profile. For gstack automation, keep `Default` clean and import X cookies into the live headed context.
9. If the user asks to move cookies into another real Chrome profile, back up both SQLite DBs first and copy/merge by cookie identity (`host_key`, `top_frame_site_key`, `name`, `path`). Do not delete source cookies unless explicitly requested. If Chrome is running, restart/reload the target profile before expecting Chrome to see newly copied cookies.

## Reply analysis / quality gate

For non-literal X replies, especially AI-agent builder, notifications-learning, and replies to Max's posts, use the local deterministic gate before browser typing:

```bash
python3 ~/.hermes/scripts/x_reply_quality_gate.py \
  --target-url "$TARGET_URL" \
  --post-text "$PARENT_POST_TEXT" \
  --reply-text "$TYPED_REPLY_TEXT" \
  --lane "$LANE" \
  --reply-mode technical-question \
  --image-summary "$IMAGE_OR_CARD_SUMMARY"
```

Add `--has-media --media-reviewed` when the parent has meaningful image/video/card context. This is now the internal analysis step: inspect post + media, pick reply mode and length, then gate for specificity and semantic duplicate risk. Require JSON `allowed: true` before `x_reply_preflight.py`, before `x_post_guard.py attempt`, and before any browser click/focus/type.

The gate intentionally blocks same-meaning repeats even if the target handle differs. It also encourages varied reply length: micro observations for simple posts, short concrete questions for build/demo posts, and medium/long answers when the parent asks something substantive.

For AI-agent builder outreach, prefer a bounded drafting/review subagent when the cron/session has delegation available, but keep it invisible and lightweight. The live browser flow should still look human: one search query at a time, Latest, inspect posts, click reply/open, type in the composer, visually review, submit, close/back, then continue only if the current query/thread has more worthwhile posts.

The subagent drafts only from supplied parent-post context; it must never browse, post, follow, verify, or claim completion. Parent agent still owns browser posting and all verification gates. Pass full parent text, media/card summary, recent reply bodies, and recent outcome lessons; require strict JSON with `decision`, `reply_text`, `reply_mode`, `length_profile`, `parent_point`, `grounding_anchors`, `response_hypothesis`, `why_not_generic`, `safety_flags`, and `confidence`. Post only if the subagent approves and deterministic gates pass. Favor short human replies, not long polished technical questions; avoid negations/dashes and mix observations/experience with questions.

### Operator-account monitoring lane

Use when X accounts are sources for monitoring/research rather than engagement. This is a read-only lane.

- Prefer `bird user-tweets` for lightweight polling of known accounts, especially `@garrytan` and `@steipete` for agent/tooling signals.
- Preserve exact status URLs and source handles in downstream reports so browser lanes can inspect later.
- Do not treat monitored accounts as automatic reply/follow targets. Live engagement still requires the normal headed-browser lane, quality gate, and side-effect verification.
- Do not use X API credentials for this read-only monitoring lane unless Max explicitly asks; browser-cookie/bird polling is enough.

### Completed-work X draft lane

When a coding/research/agent workflow completes and seems publicly useful for Max's personal account, load `x-post-completed-work` before drafting. It adds the post-worthiness gate: draft only if the work has a real reusable lesson, proof, and no privacy/confidentiality problem. This is not an agent-account content lane; use the X ops skills only for mechanical auth/post/readback after Max approves.

### Cross-posting to LinkedIn from X/post lanes

If an approved X post should also go to LinkedIn, treat LinkedIn as a separate publish target with its own account discovery and approval wrapper. Late/GetLate may have X connected while LinkedIn is absent; stale hardcoded LinkedIn account IDs can return `One or more accounts do not belong to this user`. Do not keep retrying Late with old IDs. Use current account discovery first, then the Social Poster/direct LinkedIn path if that is the maintained route. From the manager repo, every public-write fallback must go through `scripts/agent-broker` + `scripts/agent-post`; chat approval alone will still be blocked by the local policy gate.

### Real tool-usage social proof

Use when `agentic-tool-watch` or another subagent has actually installed/executed a tool and captured proof that it worked.

- It is okay to post a short original X note about a tool that worked well, or reply to people discussing that tool with lived feedback.
- Do not say "I used it" unless usage proof exists: version, command, output/result, and what workflow it helped.
- Replies should not sound like ads. Use different wording each time: a concrete result, a caveat, or one suggestion for better results.
- Good reply shapes:
  - "Tried it in a sandbox; the useful bit was ..."
  - "The biggest unlock for me was running it with ..."
  - "Worth pairing it with ... so the agent has cleaner context."
  - "It worked, but I’d avoid ... until ..."
- Tool-use drafting can be done by a subagent, but live browser posting/replying remains in the parent X lane with quality gates and verification.

### Screenshot + exact-status research handoff

Use when Max sends an X screenshot and/or a status URL as a signal rather than explicitly asking to reply/post. Default action is **read, verify, extract lessons, and route to the right skill/wiki**, not to post.

For Max's X bookmark learning lane, do not stop at a research digest when the bookmark points to a tool/framework/repo/package. Follow the `agentic-tool-watch` X bookmark loop: source-first classify, perform the safest meaningful sandbox/static/help/version trial when allowed, and patch the owning skill/reference with proven learning. If no trial/install is safe, report the concrete blocker.

1. Inspect the screenshot with vision when useful for media/card context.
2. Open or fetch the exact status URL; if browser/X is blocked or thin, use `bird read <url> --plain` and `bird replies <url> --plain` for grounded text and replies.
3. Prefer official sources for tool/product claims. If Firecrawl/web extract fails, use direct HTTP, GitHub, PyPI/npm, docs page embedded JSON, or browser text. Do not keep retrying Firecrawl.
4. If the post is about an agentic tool, MCP, CLI, or ops workflow, update `agentic-tool-watch` or another relevant class-level skill and add a concise reference file when the details are reusable.
5. If the post changes operating doctrine, add/update the LLM Wiki after searching existing pages.
6. Do not reply, like, follow, or post unless the user explicitly asks for an X action or the current lane is already an approved action lane.

## Lanes

### Search → Latest exact-status replies

Use when live result ordering drifts and direct tweet pages are flaky. Match the exact status URL in the current DOM, open the reply modal, type the reply, submit, then verify with `bird` replies/following.

Legacy details: `references/x-browser-latest-status-match.md`.

### Notifications triage and selective reply

Use when the goal is to work high-signal notifications rather than search. Inspect notification cells via DOM, spot-check profiles when needed, like/reply selectively, and verify after submit. Do not click stale selectors after a failed marker lookup.

Legacy details: `references/x-notifications-triage-reply.md`.

### Bird scout/review/apply fallback

Use when explicitly running the bird-based lane or when the browser lane is unavailable and the user has not required browser execution. Scout first, import into a review queue, require explicit approval, preview before applying, pace actions, and respect rate-limit cooldowns.

Legacy details: `references/bird-x-scout-review-apply.md`.

### Builder/founder connection post cards

Use when the user wants short builder connection bait with a light-mode image/card asset saved locally before posting. Keep copy short, audience-specific, and not fake or overdesigned.

Legacy details: `references/x-builder-connection-post-cards.md`.

### Hourly digest / Social Poster liked-candidate posting

Use when a Telegram/markdown digest should be dripped to X one item per run, or when Social Poster turns X likes/news into publish candidates. Select at most one postable item per run, include a canonical source URL for unfurling when appropriate, record dedupe state, and stagger scheduling away from other automation.

For Social Poster liked-post work, the current strategic preference is **not** `like = publish obligation`. Treat likes as candidate signals that must be classified, scored, and routed. Completed-work/proof posts outrank generic news. LinkedIn should not be an hourly liked-news drip unless analytics later proves that cadence is healthy. See `references/social-poster-volume-and-lane-strategy-20260624.md` for Max's captured preference, lane budgets, scoring rubric, manual command model, analytics-before-change rule, and safe rollout phases.

When preserving an existing working flow matters, snapshot preferences and inspect analytics before pausing/changing production jobs. For Social Poster liked-post autoposting, do not use fallback/generic generated cards when source media or OG extraction fails. Send failures to the social posting Matrix channel instead of publishing weak copy.

Legacy details: `references/x-hourly-digest-posting.md`.

### Trending/open-source repo posts

Use when posting about GitHub repos in a short discovery style. Verify the repo, extract a few grounded details, draft concise variants, include a link and optional screenshot/card, and dedupe scheduled runs.

Legacy details: `references/x-trending-repo-posts.md`.

## Verification Checklist

- [ ] Correct lane selected and user approval requirements respected.
- [ ] Authenticated browser or `bird` auth verified before action.
- [ ] Draft quality checked for specificity and tone.
- [ ] No stale DOM refs or positional assumptions used for live posting.
- [ ] Post/reply/follow verified after action.
- [ ] Dedupe ledger updated for scheduled lanes.

## Common Pitfalls

1. **Treating bird as default live lane.** Current default is headed gstack browser for discovery and posting; bird is verification/fallback unless explicitly requested.
2. **Posting before approval in review lanes.** Scout/review/apply requires explicit approval before apply.
3. **Clicking stale X refs.** Re-snapshot after modals and match exact status URLs.
4. **Over-posting digest or repo items.** One item per scheduled run unless the user says otherwise.
5. **Calling bookmark learning complete after research only.** For Max's bookmark-learning lane, a report that says `reviewed`/`researched` but did not safely trial/install/use actionable tools or patch durable skills/references is a workflow miss, not a neutral summary. Hand off to `agentic-tool-watch`, close the trial/blocker/rating loop, and record durable updates before morning summary.
6. **Completed-work personal-account drafts are not agent ops.** If the post is about a completed coding/research workflow and belongs on Max's personal account, use `x-post-completed-work` for the editorial gate and only return to X ops for approved posting/readback.
