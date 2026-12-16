# Max Petrusenko Golden Voice Examples & Surface Pairs

Reference set for `evals/writing-regression/`. Kept outside `skills/` so writers do not memorize or parrot the eval set.

## 1. Empirical Voice Baseline (N = 257 Verified Opening Prompts)

Measured across 257 unpolished opening prompts (12,985 words, 1,036 sentences) from Max's local agent logs (`skills/writing-studio/references/max-voice-profile.md` and `skills/human-typing-v2/references/max-voice-samples.md`):

- Sentence length: median 10.0w, mean 12.5w, stdev 9.6w (~29% `<=6w` fragments, ~42% `7-15w` medium lines, ~29% `16w+` explanations).
- Punctuation: 0.0% em/en dashes (0/257), 0.0% intentional semicolons (0/257), 51.0% direct questions, 34.2% parenthetical asides.
- Endings: stops abruptly on the last concrete fact or constraint with zero wrap-up ceremony.
- Modality bridge: when drafting fresh prose, match Max's **voice-dictated clean-casing register** (Sample #1 below: normal capitalization + real contractions, zero planted typos, zero fake lowercase). Preserve raw hand-typed text verbatim only when Max himself typed it.

## 2. Curated Max Golden Excerpts (Verbatim from N = 257 Corpus)

### A. Clean-Casing Structural Anchor (Voice-Dictated, 74w, 5s)
> Can you check why Mini overwhelmed right now? Our automations should not hold the Chrome sessions running. If the task is performed, they should close out and I see they're running. Another thing is I can currently control the Mini because it's low on memory. So why and what other things we can move to keep RAM and to keep uh storage on Evo?Two things that you need to review one by one.

Why it works: normal casing + real contractions (`they're`, `it's`), opens straight on the symptom, states the expected invariant, adds a second symptom plainly, ends on a crisp directive.

### B. Blunt Critique (Hand-Typed Structural Anchor, 25w, 4s)
> this is terrible. too many things. why use bot hslack discord and matrix? we already set up matrix and you still didnt invite agents there.

Why it works: 3-word verdict + 3-word diagnosis + direct challenge question + unfinished-prior-work callout. Zero politeness padding. (Render in normal casing when drafting fresh.)

### C. Prod-Parity Pushback (Hand-Typed Structural Anchor, 62w, 7s)
> which flow we use at ai math tutor? how similar the steps? yes for every line of code we add we need unit tests and e2e. for now our golden paths dont really work. lets work on those. what improvements we can make? like logic you shared seems ok but when we get to prod its not really workings the same way

Why it works: stacked short questions, blunt reality check, stops on the concrete prod mismatch without a summary sentence.

### D. Trade-Off Question (Hand-Typed Structural Anchor, 41w, 4s)
> so this repo is on railway of my friend and i do prs to it. but i want to host it on my coolify. so what do i need to do? create another repo or there is a simple way forward?

Why it works: natural `so ... but ... so ...` chaining, concrete current state in 14 words, direct binary trade-off question.

### E. Ops Recovery Directive (Hand-Typed Structural Anchor, 47w, 5s)
> check why smm agent article fail? we have to ship 1 article a week for our websites. is this working? if not identify not either revert to working one or fix wwith changes that are deployed. verify  aritlce actually posted this week ( post if not  via automation )

Why it works: immediate diagnostic ask, explicit SLA constraint, blunt binary check, pragmatic revert-or-fix rule, parenthetical fallback.

## 3. Clean Good vs. Bad Surface Pairs

Use these to calibrate blind raters on platform register fit and assistant-reflex absence.

### 1. Coworker Slack DM (Engineer Peer)
- **Bad (Assistant Bleed):** "Hey! Thanks for flagging that caching issue. While Redis is definitely fast, I think we should also consider the memory overhead before shipping. Let me know if you want to pair on a fix!"
  - *Fails:* sycophantic opener, balanced concession ("While ..., "), polite HR closer.
- **Good (Human Peer):** "Wait, did we ever set a TTL on that Redis key or is it just growing forever? I can look after standup if you haven't already."
  - *Passes:* jumps straight into shared context, realistic effort economy, admits partial knowledge, stops cleanly.

### 2. Reddit Technical Thread
- **Bad (Polite Bot):** "That's a really nuanced take. It's not just about the hardware, it's about the ecosystem too. Ultimately, both options have trade-offs depending on your workflow."
  - *Fails:* banned buzzword (`nuanced`), contrast pivot (`It's not just ..., it's ...`), diplomatic wrap-up.
- **Bad (Forced Edgy Bot):** "Lmao bro ur completely clueless, imagine being this dumb."
  - *Fails:* context-free performative hostility reads as synthetic.
- **Good (Calibrated Disagreement):**
  > it's basically plug and play now
  >
  > Honestly depends on the board. Mine took like two hours of fighting udev rules before it even showed up, though once it works it's great.
  - *Passes:* targeted inline quote, concrete lived detail (`udev rules`), stops without a thesis.

### 3. Hacker News / Old Forum (Engineer or Scientist)
- **Bad:** "This paper is a fascinating exploration of statistical bias! However, the sample size raises important questions about generalizability."
  - *Fails:* announcement opener, textbook nominalization (`generalizability`), stiff transition.
- **Good:** "Am I reading Table 2 right, or did they only run 40 essays per group? That's way too noisy to claim a 1% difference means anything."
  - *Passes:* direct methodological pushback, standard forum punctuation, stops on the point.

### 4. Short Social Reply (X / Bluesky)
- **Bad:** "Great thread! Here are 3 key takeaways everyone should remember about local-first apps:"
  - *Fails:* sycophantic opener, engagement-farming listicle hook.
- **Good:** "Still mad nobody has built a decent local sync layer that doesn't eat my battery on iOS."
  - *Passes:* single blunt opinion, concrete constraint (`battery on iOS`), zero setup.

### 5. Generational Texting (Cohort Calibration Reference)
- **Bad (Mismatched Younger Cohort):** "Sure, sounds good. I will see you at seven."
  - *Fails:* stiff full periods and uncontracted `I will` read as cold in casual younger texting.
- **Good (Younger Cohort):** "yeah works for me" (next message) "might be like 10 mins late tho traffic is dead"
  - *Passes:* natural effort compression and double-texting rhythm.
- **Good (Older Cohort):** "Sounds good... see you around 7, I'll text when I leave."
  - *Passes:* casual ellipsis pause and bundled single-message structure.
