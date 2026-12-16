# X builder-connect release-post safety-boundary reply, 2026-05-07

## Context

Scheduled `@maxsagent` AI-agent-builder / builder-connect lane ran once with the hard boundary that every public write had to happen through the existing headed gstack browser at `~/.hermes/skills/gstack/browse/dist/browse`. `bird` was used only for auth/readback/follow verification.

Seed query: `browser agent`.

Target: `https://x.com/TheIdealGinger/status/2052230202692878446`.

Parent post:

> Most releases add features.
>
> auto-browser v1.0.5 removes the wrong ones.
>
> I cut the social/Veo automation surface from the shipped controller, made governed mode actually enforce approvals, added real browser-agent evals, and shipped with CI/CodeQL/Dependabot clean.
>
> Sharper

Card: GitHub repo `LvcidPsyche/auto-browser`, "Give your AI agent a real browser, with a human in the loop."

Reply submitted through headed gstack UI:

> Enforced approvals are the right default for real browser agents.

Verified reply: `https://x.com/maxsagent/status/2052230959131398523`.

Follow verified: `x_fast_follow_verify.mjs TheIdealGinger` returned JSON with `results[0].following === true` after `bird follow TheIdealGinger`.

## What worked

1. Acquired shared lock `~/.hermes/state/x-browser-lane.lock`.
2. Verified `bird check --plain && bird whoami --plain` as `@maxsagent`.
3. Verified headed gstack browser auth separately on `https://x.com/home`: no login/challenge, Home/Post/Search UI present, `@maxsagent` visible.
4. Used X UI Search -> visible recent-search option `browser agent` -> Latest.
5. Extracted only visible articles with local DOM JS, selected one fresh release/build post under 2h.
6. Drafted a short observation anchored on the release's safety boundary, not generic praise.
7. Ran guard commands with Python subprocess argument lists and required allowed outputs:
   - `x_visible_card_guard.py check`
   - `x_reply_quality_gate.py --reply-mode observation --has-media --media-reviewed`
   - `x_reply_preflight.py --check-live-replies --allow-networking-copy`
   - `x_reply_decision_boundary.py --dry-run`
   - `x_post_guard.py check/attempt`
8. Marked the exact visible target article and clicked its reply button in gstack.
9. Modal composer opened at `/compose/post` with `dialogs: 2`; it was valid because it showed `Replying to @TheIdealGinger`, one focused `tweetTextarea_0`, and one enabled `tweetButton` after typing.
10. Verified exact composer text before submit.
11. Submitted with `[data-testid="tweetButton"]`, then readback with `bird replies` found the `@maxsagent` reply, allowing the leading target mention prefix.
12. Followed selectively and verified by parsing `x_fast_follow_verify.mjs` JSON.
13. Recorded sent status in `x_post_guard.py`, `x_visible_card_guard.py`, and `x_continuity.py`.
14. Removed temporary `data-hermes-*` markers and verified cleanup: Search Latest URL, `dialogs: 0`, `composers: []`, `disabledSubmit: 0`, `markers: 0`, not `/compose/post`.

## Durable lesson

For AI-agent-builder release posts that emphasize removing risky surfaces, enforcing approvals, evals, CI, or other safety boundaries, the best reply shape is one compact observation naming the shipped safety boundary.

Good shape:

- 6-14 words.
- Echo one concrete shipped constraint: approvals, evals, human-in-the-loop, CI, sandboxing, governed mode.
- No generic praise like "love this" or "great work".
- No forced `Let's connect.` unless the post is a simple builder/founder connection card rather than a technical release note.

Example:

> Enforced approvals are the right default for real browser agents.

## Search-ref pitfall repeated

Home search refs can invalidate after focus. In this run, `fill @e124 "browser agent"` failed because clicking the search box opened the recent-search popover and invalidated the ref. The safe recovery was to click the visible `browser agent` recent-query option, then switch to Latest. Do not retry stale refs in a loop.
