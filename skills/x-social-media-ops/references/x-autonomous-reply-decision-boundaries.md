# Autonomous X Reply Decision Boundaries

Session lesson from 2026-05-02: improving Max's `let's connect`/builder reply lane is not primarily a copywriting problem. A no-human loop needs layers that replace the human's implicit judgment, restraint, and taste.

## Durable operating principles

- **Selectivity beats reply quality.** Only engage where the conversation is early enough, the audience overlaps Max's niche, and the original post has intent, tension, or a real question/claim.
- **Negative filtering first.** The system should be better at deciding “do not reply” than at generating replies. A healthy autonomous lane may reject 80–95% of candidates.
- **Uncertain means skip.** Ambiguous target, stale thread, saturated replies, generic post, weak audience match, or unclear value-add → reject.
- **Novelty is structural, not just wording.** Vary stance (agree/disagree/extend/question), depth (short vs analytical), structure, openings, and tone. Do not reuse the same hook or networking line repeatedly.
- **Volume is adaptive.** Start low. Increase only when visibility/engagement is healthy. Decrease aggressively on hidden replies, no impressions, or engagement collapse.
- **Feedback replaces human taste.** Continuity/outcome logs should decide which target classes, reply structures, and stances survive.
- **Replies need positioning.** They work when they establish niche authority or point back to strong original content. Empty “networking” replies are fragile.

## Robust layers to build

1. Candidate scoring:
   - recency / early-thread signal
   - domain/audience overlap
   - intent/tension/question signal
   - author/account fit
   - saturation/reply-count penalty when available
2. Rejection filters:
   - stale thread
   - generic engagement bait
   - bot/spam vibe
   - duplicate target/recently contacted author
   - low confidence / missing context
3. Novelty guard:
   - compare against recent reply text and structural pattern
   - block repeated hooks, fixed phrase templates, and same stance/depth overuse
4. Pacing/volume guard:
   - daily/hourly caps
   - cluster + idle windows rather than mechanical constant posting
   - pause on visibility suppression indicators
5. Outcome loop:
   - log candidate score, reply pattern, post status, follow verification, visibility/outcome
   - reinforce target/pattern pairs that surface; retire invisible ones
6. Stop conditions:
   - auth challenge
   - hidden reply detected
   - unexpected account/session
   - rate limit or duplicate errors
   - low recent visibility

## What not to implement

Do not build platform-evasion systems: proxy rotation, CAPTCHA/challenge bypass, cookie/auth mutation, or fake-human anti-detection layers. Those are brittle account-burning tactics. The durable “stealth” is restraint, selectivity, pacing, novelty, and clean stop conditions.

## Implementation notes for Max's lane

- Keep the cron job compact, no-skill, result-file oriented, and routed away from Codex when social/browser context triggers false positives.
- Use MiniMax for social/X reasoning after a smoke test.
- Verify with synthetic candidates before any live run.
- Parent Telegram should dispatch/observe; mini/background worker should execute/report.
