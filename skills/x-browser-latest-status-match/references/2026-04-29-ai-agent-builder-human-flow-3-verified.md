# 2026-04-29 AI-agent-builder human-flow run: 3 verified

## Scope

Scheduled cron run of the AI-agent-builder X lane using Max's corrected human-shaped workflow:
- headed gstack browser for discovery/posting
- one visible search seed at a time
- browser typing and composer review before submit
- bird only for auth, reply verification, follow, and follow verification

Seed used: `ai agents`.

## Verified targets

1. `@samwoods`
   - Parent: `https://x.com/samwoods/status/2049586280569393648`
   - Topic: splitting a Facebook-ads agent into separate cognitive tasks
   - Typed reply: `splitting by cognitive task is the real unlock`
   - Reply URL: `https://x.com/maxsagent/status/2049587918931415550`
   - Verification: `bird replies 2049586280569393648` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs samwoods` returned `results[].following=true`.

2. `@sushibir`
   - Parent: `https://x.com/sushibir/status/2049587925776785415`
   - Topic: orchestration contracts vs vague delegation
   - Typed reply: `contracts make delegation feel testable`
   - Reply URL: `https://x.com/maxsagent/status/2049588339427160302`
   - Verification: `bird replies 2049587925776785415` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs sushibir` returned `results[].following=true`.

3. `@wayanhq`
   - Parent: `https://x.com/wayanhq/status/2049587303115624720`
   - Topic: creative AI pulled into the same toolchain as code agents
   - Typed reply: `quality control becomes the bottleneck fast`
   - Reply URL: `https://x.com/maxsagent/status/2049588828533375399`
   - Verification: `bird replies 2049587303115624720` returned the `@maxsagent` reply; `x_fast_follow_verify.mjs wayanhq` returned `results[].following=true`.

## What worked

- Started from X Home, used the visible Home search field, searched `ai agents`, switched to Latest, then inspected visible posts.
- Chose one candidate at a time; no bulk seed harvesting.
- Direct status pages hydrated and exposed inline reply composers:
  - composer: `[data-testid="tweetTextarea_0"]`
  - submit: `button[data-testid="tweetButtonInline"]`
- Real `$B type` enabled the Reply button.
- Composer review was done with JS before submit, confirming the visible text and enabled button.
- Quality gate, preflight, and atomic post guard all ran before browser typing.
- After each submit, the browser showed reply count increment and a fresh inline `@maxsagent` reply.
- `bird replies <parent>` provided concrete reply IDs immediately.
- `x_fast_follow_verify.mjs` was parsed via `results[].following`, not top-level `following`.

## Pitfalls reinforced

- `$B wait --networkidle` timed out after every submit. This did not indicate failure; browser inline evidence and `bird replies` verified success. Do not retry/post again just because networkidle timed out.
- Naive DOM media detection (`article img`) can flag avatars and non-target Discover-more cards. Meaningful media means the target post itself has media/card content that affects reply meaning. For text-only targets, pass a concrete image summary such as `no meaningful media; text-only post` and log `media_reviewed=true`.
- X may prepend the target handle to stored reply text; reports should use the final `bird replies` text for exact posted text.

## Continuity rows

The run wrote:
- 3 `x_continuity.py interaction` rows
- 3 `x_continuity.py outcome` rows
- 3 `x_post_guard.py record --status sent` rows

Shared metadata included:
- `human_flow=true`
- `query="ai agents"`
- `reply_mode="observation"`
- `composer_reviewed=true`
- `quality_gate_allowed=true`
- `preflight_allowed=true`
- `gbrain_used=true`
- `follow_verify_shape="results[].following"`
