---
name: x-post-completed-work
description: Reference module for the public-closeout step inside Max's full nontrivial-workflow loop. Use only after web/source discovery, ticket/continuity, subagent lanes, review, and durable brain/wiki/skill updates are complete; then draft 1-2 personal-account X posts, require confirmation, post, and verify.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, drafting, coding-flow, build-in-public, social-proof]
    related_skills: [x-social-workflows, x-social-media-ops, humanizer, multi-lane-research-orchestration]
---

# X post completed work

Compatibility note: this is not the class-level owner of the workflow. The owner is `multi-lane-research-orchestration`; this local module is only a reference/checklist for the optional Max personal-account public-closeout tail step. Prefer patching the orchestration umbrella and its references for workflow changes.

## Purpose

Use this skill as the final public-closeout reference module inside Max's full nontrivial-workflow loop, not as a standalone workflow.

The parent workflow is:

```text
web/source discovery
  -> ticket/continuity
  -> subagent lanes
  -> spec/quality/source review
  -> brain/wiki/manager/skill updates
  -> optional Max personal X draft
  -> Max confirms exact draft
  -> post + verify
```

This module only owns the optional Max personal X draft/post tail step.

Account boundary:

```text
this skill = Max's personal X account / personal founder-builder voice
agent X skills = agent account operations, replies, outreach, digests, and automation lanes
```

Do not blend the two. This skill drafts in Max's voice about work Max/Hermes actually did. It should not sound like @maxsagent, a bot changelog, or an automated outreach lane.

Session-specific detail for this correction lives in `references/personal-account-boundary-20260503.md`.

When a task is completed, verified, and genuinely useful, pause for a small editorial gate:

```text
completed work -> evidence -> value gate -> X draft -> Max approval -> optional post via X workflow
```

Default output is a draft, not a live post.

## When to use

Use after work that includes at least one of:

- researched, implemented, and verified a nontrivial task;
- discovered a workflow most people do not use yet;
- turned a failure mode into a repeatable guardrail;
- created a useful skill, script, tool, test, runbook, or automation;
- found an operational lesson from real agent work;
- improved the coding loop in a way other builders can reuse.

Skip when:

- the task was routine maintenance with no reusable lesson;
- the claim cannot be verified;
- it would expose private code, client context, secrets, credentials, or internal names;
- the post would mostly be "I used AI" without a concrete mechanism;
- the artifact is still broken or untested;
- Max is not happy with the result;
- the draft would fit the agent account better than Max's personal account.

## Value gate

Before drafting, answer this in one compact block:

```yaml
post_worthiness:
  verdict: draft | skip | ask_max
  why: string
  reusable_lesson: string
  proof: string
  what_not_to_claim: [string]
  privacy_risks: [string]
```

Post-worthy work usually has:

- a non-obvious move;
- a before/after improvement;
- an artifact or proof path;
- a concrete lesson another builder can use;
- a caveat that makes it honest.

Weak post signals:

- "shipped a thing" with no lesson;
- generic AI-agent excitement;
- vague productivity claims;
- performative build-in-public;
- bragging without a mechanism.

## Draft inputs

Collect the smallest grounded packet:

```yaml
completed_work_packet:
  task: string
  problem: string
  non_obvious_move: string
  artifact_or_change: string
  verification: string
  lesson: string
  caveat: string
  audience: builders | ai_agents | devtools | startup_ops | general_tech
  forbidden_details: [string]
```

If evidence is missing, draft less or skip. Do not invent metrics.

## X draft shapes

### 1. Single useful post

Use when the lesson fits in one thought.

```text
<plain observation from the work>

<what changed / what we built>

<lesson others can reuse>

<caveat or constraint>
```

### 2. Tiny field note

Use when the lesson is operational and fresh.

```text
field note from today's agent work:

<problem>
<non-obvious fix>
<why it matters>
```

### 3. Mini-thread

Use only if one post would become cramped.

```text
1/<hook: concrete result or surprising lesson>

2/<what failed or was missing>

3/<what we changed>

4/<reusable rule>
```

Default to single post. Threads need a reason.

## Style rules

Max's personal-account X style for this lane:

- first-person when it helps: "I/we" is fine because this is Max's account, not the agent account;
- founder-builder/operator voice, not bot voice;
- human, useful, agentic-line shaped;
- short lines, readable on mobile;
- one concrete mechanism per post;
- no corporate victory lap;
- no hashtags unless Max asks;
- no emojis by default;
- no "excited to share";
- no fake humility;
- no generic "AI will change everything";
- no claiming public release if it is private/local;
- make it dumbed-down enough that another builder can reuse the idea.

Good language:

- "tiny thing that helped today..."
- "the useful part wasn't X, it was Y"
- "I keep seeing agents fail here..."
- "we added a gate for..."
- "worth stealing if you run agents..."

Bad language:

- "revolutionizing workflows"
- "game changer"
- "unlocking productivity"
- "multi-agent synergy"
- "thrilled/excited to announce"
- "this is the future"

## Approval and posting boundary

Drafting is allowed after the value gate.

Posting is a separate external side effect. Do not post unless Max explicitly says to post/apply/publish this draft now.

If approved for X posting:

1. Load/use `x-social-workflows` or `x-social-media-ops` only for the mechanical posting/auth/readback lane.
2. Verify the destination is Max's personal account, normally `@petrusenko_max`, not an agent account.
3. Use the established browser/bird lane for the current machine.
4. Submit only the approved text.
5. Verify readback before claiming success.
6. Log the posted URL if available.

## Closeout integration

At the end of a completed nontrivial coding/research/workflow/skill task, run the gate automatically and include a small section when the result is post-worthy:

```text
X draft gate: draft | skip
Reason: <one line>
Drafts:
1. <copy-ready draft>
2. <optional second variant if meaningfully different>
```

Default to 1-2 drafts, not a menu of many options. If Max confirms one, post that exact approved text through the X posting lane and verify readback.

Do not force this section on tiny/routine tasks. Use taste.

## Examples

### Example: agent workflow guardrail

Post-worthiness:

```yaml
verdict: draft
why: The workflow turns a common agent failure into a reusable guardrail.
reusable_lesson: Treat parent agents as controllers, delegate lanes, and use observer sidecars for process drift.
proof: Skill + manager + wiki + GBrain were created and verified.
what_not_to_claim: ["public product", "benchmark improvement", "fully autonomous posting"]
privacy_risks: ["local file paths if too detailed"]
```

Draft:

```text
tiny agent workflow thing that felt worth keeping:

when a task gets broad, the parent agent should stop acting like the worker.

make it the controller.
spawn bounded lanes.
add a small observer that only watches for drift: shallow sources, duplicate work, missing verification, cost blowups.

observer recommends.
controller decides.

simple, but it prevents the agent from turning every task into one giant context soup.
```

### Example: skip

```yaml
verdict: skip
why: The task was useful locally but has no public lesson beyond routine cleanup.
reusable_lesson: none
proof: tests passed
what_not_to_claim: ["major workflow improvement"]
privacy_risks: []
```

## Verification checklist

- [ ] Completed work was verified before drafting.
- [ ] Destination is Max's personal account, not an agent account.
- [ ] Value gate says draft, not skip.
- [ ] Draft is grounded in a real artifact/result.
- [ ] Private/client/internal details removed.
- [ ] No invented metrics or exaggerated claims.
- [ ] Style passes humanizer/anti-slop check.
- [ ] Posting withheld unless Max explicitly approves.
- [ ] If posted, X readback verified.
