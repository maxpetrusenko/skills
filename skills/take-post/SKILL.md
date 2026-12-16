---
name: take-post
description: "Use when a real moment in Max's week (a finished thing he shipped, an intro, a meeting, a conversation) earns a sharp, stealable opinion worth a long-form X post. The 'take' lane: real trigger, one question, a one-line thesis, ordered steps where the order is the insight, a business outcome, an owner and a cadence, a two-line close. Long-form, sentence case, numbered steps and one real @tag allowed. Drafts only; never publishes."
version: 0.1.0
author: built for Max, 2026-11-06
license: private
metadata:
  hermes:
    tags: [x, social, take, opinion, long-form, draft]
    related_skills: [post-video-director, unslop, content-publishing]
---

# Take post

Max writes posts where a real moment earns an opinion a reader can steal and argue with. This is the lane for that shape. It coexists with the completed-tool lane (short, lowercase, "steal this"). The two never merge: completed-tool reports a finished tool in one or two lines; the take post reasons out loud from a real moment in long form.

The drafter picks the lane per source feed. Finished-tool changelog entries go to the completed-tool lane. Real moments that carry an opinion (finished work reframed as a lesson, an intro, a meeting, a conversation) go to this lane via `xr_completed_tool.py --lane take`.

## The shape (reproduce this, never the topic)

In order:

1. **Real trigger.** A named, concrete event from the source: a finished thing Max shipped, an intro, a meeting, a conversation. If the source names a real external account that credited or introduced him, @tag it once, and only then.
2. **One sharp question.** The single question a reader in the niche (AI agents, automation, building companies) is also asking, raised by that trigger. One line.
3. **Thesis.** Max's answer in one line. A clear opinion someone could disagree with.
4. **Ordered steps.** Two to four numbered steps where the ORDER is the insight. Each step: what to do, why it comes there, and the failure mode if you skip or reorder it.
5. **Outcome that is not only engineering.** The business or human result, not just latency or uptime. Deals closed, revenue, what it changed for a person or the company.
6. **Owner and cadence.** Who holds this and how often they revisit it. Operational, so the routine is copyable, not just the idea.
7. **Two-line close.** First line names what stays uncertain. Second line is a memorable reframe the reader keeps.

## Why this shape works (encode these, do not copy the topic)

1. Real trigger: a named real event or person, credited and tagged. Never invented.
2. One sharp question a reader in the niche is also asking.
3. Thesis in one line.
4. Ordered steps where the ORDER is the insight, each with a why and a failure mode.
5. A business outcome, not only engineering metrics.
6. Owner plus cadence (who, how often): operational, stealable.
7. Two-line close: uncertainty, then a memorable reframe.
8. Earned from Max's own stack and experience without naming internals.

## Sources allowed

- Max's own finished work (what he shipped and verified).
- A real intro, meeting or conversation Max had.
- The real external account that credited or introduced him, as the one @tag.

Never a source that isn't real. No invented founder, intro, meeting, number, deal or outcome. No private names of clients, groups, job search, money or health. A person named in a source's `why` who is not the public credited source stays out of the post.

## The facts rule

Every detail in the post traces to the source. The real object, the real number, the real before and after, the real person only if the source names them as the public credit. If it isn't in the source, it isn't in the post. The opinion itself has to be earned: the steps, the outcome, the owner and the cadence all trace to something real. An opinion with no proof behind it is noise, not a take. If the source cannot carry the full shape with real detail, stay silent. Silence is a good result.

## Format rules (how this lane differs from completed-tool)

- Long-form, up to 1400 characters (aligned with the repo `saveable` lint profile cap; the completed-tool lane stays at 280).
- Sentence case allowed (completed-tool stays lowercase).
- A numbered list is allowed for the ordered steps (completed-tool forbids it).
- One @tag allowed, only for the real credited source (completed-tool allows none).
- Still forbidden: links, hashtags, em dashes and spaced hyphens, "save this", "the hard part is", "the difference is", "the main point is", "i'm building", internal field names, home paths, invented numbers.

## Unslop gate (mandatory)

Run the unslop skill on every draft before it is scored, same as all text generation. Cut AI tells, hedges, set-up lines and filler. The draft reads as Max's own note or it does not ship.

## Scoring

An independent scorer rates 0 to 5 on eight dimensions: novelty, stealable, proof (earned from real experience), hook, specificity, **stance** (a clear opinion a reader can argue with, in place of the completed-tool lane's `feedback_bait`), save_shape, craft. Ship at **28 of 40 or more** with no visual blocker. A dimension with no evidence from the source scores 0. The scorer also vetoes any post not supported by the source or carrying a private detail.

## Media

Default to **image** (one clean ordered-steps card) or **no media**. Choose video only if the source holds a real turn a card can't carry. See `post-video-director`.

## Reference example (Max's own writing: the target shape, not the topic)

> Shoutout to Boardy (@boardyai) for introducing me to an early-stage founder this morning. They're building an AI agent product and facing an important question:
>
> Should they build their own LLM or keep renting one?
>
> My take: if you can't build everything, decide what you must own.
>
> Start with your company's brain: its conversations, memory, decisions, and data. Own the infrastructure that makes agents reliable and models replaceable. Buy everything else.
>
> Self-hosting open-weight models is increasingly practical and can be cheaper than frontier APIs at sufficient scale. But training your own model is a different investment.
>
> The order matters:
>
> 1. Memory first. Build a durable, permission-aware conversation and event layer. Store important interactions, agent actions, and handoffs. Make them recoverable, auditable, and routable. Without this foundation, agents lose context and systems become disconnected.
> 2. Measure outcomes. Track task success, failures, latency, and cost per successful task. But don't stop at engineering metrics. How many deals did agents close? How much revenue did they generate? Nobody should have to take their performance on faith.
> 3. Control your models. Keep providers interchangeable. Evaluate self-hosted models against frontier APIs using the same tests, quality thresholds, and cost budgets. Move workloads in-house when the numbers justify it.
>
> Revisit the build-vs-buy decision monthly. Give someone responsibility for following research, testing alternatives, and challenging yesterday's architectural choices.
>
> Nobody knows which model will lead AI a year from now.
>
> But you can build a company that can replace its model without losing its brain.

## Files

- Writer prompt: `~/.hermes/state/x_routines/prompts/take-post.txt`
- Scorer prompt: `~/.hermes/state/x_routines/prompts/take-post-score.txt`
- Drafter: `~/.hermes/scripts/x-routines/xr_completed_tool.py --lane take`
- Scorecard dims: `scorecard.DIMS_TAKE` in `post-video-director/scripts/scorecard.py`
- Drafts land in `~/.hermes/state/x_routines/drafts/<date>-take-<key>/`. Nothing here publishes.
