# Antithesis-budget pass (2026-08-21, modern-life-feels-fake v15)

Third review wave on "Why Does My Life Feel Fake?" — AFTER the negation-density
pass (v14) already cut markers 64→42. Reviewer: "the rhetoric is still built
around paired opposites, reversals, and corrective pivots." Negation count is a
PROXY, not the real gate: an essay can be clean of "not X, but Y" and still run
on antithesis as its default sentence engine.

## What the reviewer flags (the deeper device)

- claim → reversal → aphorism cadence: "X looks like this → actually it is Y"
- paired one-line contrasts: "The interface can resemble the experience. / It
  cannot carry the same cost."
- "X is not Y. X is Z." structures ("The aim is not purity. The aim is contact.")
- noun opposition piles: progress/sedation, discipline/avoidance,
  interface/experience, efficiency/friction, fame/significance,
  matching/love, mirror/transcendence, optimization/reality, purity/contact —
  individually fine, collectively engineered.

## Budget rule (enforce BEFORE external rating, not after)

- No more than ~1 explicit antithesis per 400-500 words, reserved for
  thesis-level lines.
- If two adjacent paragraphs both end in an opposition, rewrite one as
  description, causality, scene, or example.
- Remove "fake opponent" constructions where the X side was never seriously
  proposed ("The aim is not purity. The aim is contact." → "The aim is
  contact.").
- Prefer one-sided declarative sentences when they are already strong.
- Keep only the best 20-30% of reversal constructions. Worked keep-list
  (modern-life v15, 5 kept in ~2,000 words):
  - "The most meaningless day does not look like disaster. It looks efficient."
  - "The danger is not that the internet is unreal. The danger is that it is
    almost real."
  - "Some friction is not inefficiency. Some friction is intelligence that has
    not been flattened into data."
  - "These are not bugs. They are the weight that proves the thing is real."
  - "The way back is not another interface."

## Rewrite patterns that worked (v15)

- Pair → causal prose: "The interface can resemble the experience. It cannot
  carry the same cost." → "Interfaces can reproduce many visible features of an
  experience while removing the inconvenience, obligation, and exposure that
  gave the original experience its weight."
- Pair → ordinary description: "The public story is discipline. The private
  mechanism is avoidance." → "What looks like discipline from the outside can
  also become a way of staying too busy to hear what stillness brings up."
- Aphorism pair → fold into preceding paragraph: "Imprisonment is unnecessary.
  It only needs to keep offering respectable escapes." → append "No prison is
  required when respectable escapes are always available." to the paragraph.
- Fake-opponent removal: "The aim is not purity. The aim is contact." → "The
  aim is contact."
- Negated goal → affirmative consequence: "The goal is not to suffer more..."
  → "Treating every unsmoothed edge as a product defect eventually shrinks the
  range of experience we can tolerate."
- Section heading de-load: "Love is not a matching problem." → "Love is more
  than a matching problem."
- Quote-card clusters → keep the 2 most distinctive, drop the sweeping ones
  (proves-cluster: kept "Effort proves care." + "Awkwardness proves another
  person is present.", dropped "Sadness proves attachment." + "Boredom proves
  the mind has not been fully outsourced.").

## Verification

- Grep for the structural forms: `grep -nE "is not |are not |not that |isn't|aren't"` — expect
  ONLY the keep-list lines plus single-sided descriptors (e.g. "The simulation
  is not a villain" is one-sided, not a paired reversal — fine).
- Craft-lint negation count is informational; the real check is paired-reversal
  density, which the lint does NOT count — read for the pattern, don't trust the
  number.
- Do NOT do a second global antithesis pass once the budget is met — reviewers
  explicitly warned another aggressive pass "could flatten the voice" (v16 was
  only 3 targeted fixes, then publish-ready).
