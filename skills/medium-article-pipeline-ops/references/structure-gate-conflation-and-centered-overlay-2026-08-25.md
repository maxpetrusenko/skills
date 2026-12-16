# Structure-gate vs craft-gate conflation + centered hero overlay (2026-08-25, negative-time)

Two corrections that came out of the negative-time v3 round. The first is a reporting trap, the
second overrides an earlier reference's composition advice.

## 1. "Gate PASS" from the CRAFT linter is NOT the structure gate

The anti-slop craft linter (`scripts/medium-craft-gate-lint.py`: word count, em-dash count,
not-but counts, pivots, "0 antithesis / 0 apostrophes") is a **non-blocking, advisory** gate. The
BLOCKING gate is `scripts/medium-structure-gate.py` (TLDR blockquote under the hero, wired hero
overlay, read-next before Sources, About-author after Sources, local non-stock body frames, real
markdown lists, >=3 inline citations at claims, zero banned patterns).

Trap hit this session: a prior round reported "gate PASS — 1,563 words, 0 em dashes, 0 not-but,
0 antithesis, 0 aphorisms." That is the CRAFT gate. The `medium-structure-gate.py` was never run
on the file, and when run it **FAILED**:
- TLDR blockquote missing under the hero (the article opened with a subtitle, not a `>` blockquote).
- 1 corrective-negation hit: "No photon outran light, no signal went into the past, **but** …"
  (the structure gate's regex catches the "no … but" pivot that the craft linter's looser
  not-but counter missed).

Rules:
- Forward ONLY a `medium-structure-gate.py` PASS as "gate passed". If you only have craft-linter
  numbers, name it "craft gate" explicitly — never "gate PASS".
- Run `medium-structure-gate.py` yourself on the FINAL article file before export; the structure
  gate strips the "(add the real URL)" placeholders? No — it only validates structure, so also
  sweep for leftover placeholders ("add the real Medium URL", "(add the exact YouTube link)")
  before declaring it clean.
- The TLDR fixes the missing-blockquote failure; a "no/never … but/yet" sentence is the negation
  hit — rewrite it affirmative (e.g. "Dispersion reshapes the pulse so its peak advances… Photons
  never exceeded the speed of light, and no signal entered the past.") .

## 2. Hero overlay must be CENTERED — overrides the "lower ~third" advice

Max 2026-08-19: "overlay for images must be in the middle". The overlay text goes in a
semi-transparent dark band across the **VERTICAL MIDDLE**, text anchored `mm`. Do NOT use a
bottom / lower-third band — that is non-conforming and was corrected on the negative-time hero
(initial composite put "THE NUMBER / WAS NEGATIVE" in a bottom band; re-done centered).

For a generated hero whose CENTER is bright (a light-pulse / atom-cloud glow), the centered dark
band sits over the brightest part, so use a black stroke pass under the white bold text (8-dir
stroke) to keep it legible. Band height ≈ 24% of frame height; two centered lines stacked.

> NOTE: this corrects `references/new-source-frame-sourcing-and-digest-segmentation.md` section 5,
> which still describes a "semi-transparent dark band across the lower ~third". Section 5 is
> wrong on placement. The centered rule above is authoritative (Max's 2026-08-19 rule).
