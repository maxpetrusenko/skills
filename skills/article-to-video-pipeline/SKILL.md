---
name: article-to-video-pipeline
description: "Use when turning articles into YouTube videos."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [youtube, video, crosspost, seo, thumbnails, content-pipeline]
    related_skills: [medium-article-pipeline-ops, video-face-swap, web-search-stack, multi-lane-research-orchestration, social-poster-ops]
---

# Article → Video → Crosspost Pipeline

## When to use

Max already publishes articles on a schedule. Use this skill for any work that turns a published (or
about-to-publish) article into a YouTube video, a vertical Short, a TikTok post, or an automated
thumbnail — and for planning or extending that pipeline.

Trigger phrases: "crosspost video to youtube", "video version of this article", "automate thumbnails",
"plan how we do video", "youtube pipeline".

Not for one-off editing of existing footage (use `video-segment-editing`), for face-replacement mechanics
(`video-face-swap`), or for article writing itself (`medium-article-pipeline-ops`).

## The thesis this pipeline exists for

One YouTube video can rank in AI Overview + Google + YouTube at once, and video competition on commercial
`[tool] review / pricing / alternatives` queries is near zero. Treat this as a confirmed STRATEGY from an
outside source, NOT a confirmed result in Max's niches.

- **Verify before scaling.** Publish 2-3 videos, then read the traffic-source report for `Google Search` /
  AI Overview referrals and check whether the video is cited. A stranger's one-niche anecdote is not a law,
  and the whole build is a bad bet if the effect does not reproduce.
- **The article is generated FROM the transcript, not the other way round** — that is where the "real human
  verdict" advantage comes from. Max's twist: the article already exists, so the transcript becomes an
  UPDATE to the live page plus an embed, not a new page.
- The source's own honest caveats to keep repeating to him: these videos do not grow the channel (the metric
  is business, not views), and obviously-AI faceless video kills the trust the play runs on.

## Non-negotiables (Max's constraints)

1. **Real face on camera. AI does everything except the presenter.** The presenter layer is the one part that
   must be real. Keep a synthetic-avatar/lip-sync path as a labelled FALLBACK for weeks he cannot film,
   never as the default.
2. **No manual editing.** Anything that needs an editor's hand must be scripted or committed to a repeatable
   template. A lane that ends in "then adjust it in CapCut" is not finished.
3. **Existing tools over custom code.** Find the library, template, SaaS, or skill that already does it and
   combine them; do not write a bespoke renderer.
4. **Paid tools carry a real, dated price and are flagged for Max's approval.** Never assume a subscription.
   Free-first: his free search stack, OSS, hardware he already owns (FaceFusion is already installed locally).
5. **Every third-party repo, skill, or plugin gets a security verdict before adoption** — see the gate below.
   "Trending on GitHub" is not a security review.

## Response shape for a "how do we do this" ask

Max asks for plans as ratable artifacts, not prose. Deliver in this order:

1. **A numbered job inventory written to a file** — every distinct workstream the pipeline needs, one row
   each, plus nested sub-jobs where one lane hides more than one decision. He explicitly wants the COUNT so
   the list can be rated and improved; a prose plan cannot be rated.
2. **Ratings per job, 1-5**, on exactly these axes: money per video · Max's time per video · build effort ·
   ranking leverage · risk. Higher is better only for leverage. Say the ratings are yours and invite him to
   re-score before the research lands.
3. **Research fan-out** on the 3-4 highest-uncertainty jobs, using the shared-brief-file pattern below.
4. **A short CLI reply** — what the outside source actually claims, the job count, where the inventory file
   is, which lanes are running, which are queued, and the one decision that blocks design. No preamble.

## Research fan-out: one shared brief file

When several lanes share the same background, write it ONCE and point every lane at it:

```
~/Desktop/Projects/<pipeline-name>/
├── JOBS.md               # the numbered inventory + ratings (the ratable artifact)
├── RESEARCH_BRIEF.md     # shared contract: goal, constraints, tooling, output format, security gate
└── research/NN-<part>.md # one deliverable per lane, NN = the job number it answers
```

- The brief carries: who/what/why, the non-negotiable constraints, the required output structure, the web
  tooling that actually works here (with the commands), and the per-item verdict every lane must return.
- Repeating a 2-4k-token blob inside each child prompt multiplies cost and lets hand-copied variants drift,
  so two lanes answer to two slightly different contracts. One file also lets Max amend the contract without
  touching a prompt.
- Number deliverables by the job number they answer so a lane result maps back to the inventory instead of
  becoming an orphan document.
- **Every lane writes its deliverable FILE before its summary, and the summary only points at the path.**
  A context cap or a failed final call then loses the summary, not the work.
- Cap the fan-out at four lanes in flight; queue the rest and name them in the reply.

## Security gate for any recommended tool

Verdict `pass | pass-with-caveats | reject` plus the evidence for every candidate tool, repo, skill, or SaaS:

- install path — `curl | bash`, opaque installer, pip/npm postinstall, unverified Docker registry, sudo;
- outbound behaviour — telemetry, phone-home, where an API key gets stored;
- local access — credentials, browser cookies, keychain, SSH keys, whole-home reads;
- license, stated separately for the code and for the model weights (non-commercial weights are a trap);
- maintenance signals — last commit/release, open-issue ratio, owner;
- hosted SaaS — data retention, whether uploads train their models, ToS limits.

Cite the file, line, or URL that proves it. A recommendation without a verdict is not finished.

## Thumbnail quality bar

Thumbnails are their own deliverable with their own prompt and skill. The bar is a human-composited look, not
raw image-model output: the face cut out with direct eye contact, a dark/branded plate, one high-contrast
2-4 word text overlay spelled correctly, and badge/icon accents that carry the story. Split the work — the
image model makes the art layer, code composes the text/badge/layout layer, because image models mangle exact
text. Judge a candidate against a real reference thumbnail, never against the prompt.

## Pitfalls

- **Do not open with a tool recommendation.** For "how do we do this", the first artifact is the job inventory;
  naming Screen Studio or ComfyUI before the workstreams are enumerated produces a plan for a different
  project than the one asked for.
- **Do not let the presenter ambiguity sit.** Whether he films each video or reuses a base take with lip-sync
  changes the rig, the script format, and the research weighting. Ask it as one line inside the plan delivery,
  with a stated default — do not silently assume.
- **A lane that only lists tools is not a lane result.** Each returns the recommended combination, the
  integration order, the steps left manual, and what could not be verified.
- **Do not report unverified prices or capabilities as fact.** Every price gets a date; anything unverifiable
  is labelled `unverified` in the deliverable.

## Support files

- `references/pipeline-job-inventory.md` — the numbered job inventory with the rating axes, nested sub-jobs, and
  the research-lane wave structure. Extend it in place as lanes land; do not create a per-session copy.
