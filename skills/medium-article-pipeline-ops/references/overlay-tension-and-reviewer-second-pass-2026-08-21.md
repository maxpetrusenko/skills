# Overlay Tension + Reviewer Second Pass (2026-08-21, laundry-detergent v15)

Companion to `references/hd-frames-gemini-hero-and-review-feedback-2026-08-21.md` — captures the
SECOND reviewer pass (9.4/10, accepted package) and the overlay-tension rule that emerged.

## Hero overlay text must ADD TENSION, not explain the thesis

Reviewer scores for overlay candidates on "Your Laundry Detergent Is Selling You the Feeling of
Clean":
- IT SMELLS CLEAN — 9.7 (pick; image says clean, overlay says smell, headline asks if they're the same)
- THE NOSE IS EASY TO FOOL — 9.6
- WHAT DID THE WORK? — 9.5
- CLEAN HAS A FORMULA — 9.3
- CLEAN IS A CHEMICAL STORY — 8.9 (educational explainer, no curiosity)

Rule: when a hero overlay reads like an explainer, generate 4-5 short alternatives that HOOK the
title's implication instead of restating the thesis, and pick with the same vision lane that judges
the final article. Overlay should create a small contradiction with the visual.

## Second-pass content fixes (all shipped in v15 final)

- Subtitle final: "The bottle sells scent, convenience, and reassurance. The washer only cares
  whether the dirt came off." (reviewer refined their own first pick: scent, not fragrance).
- Opening order: Title -> Subtitle -> Hero -> hook sentence ("The laundry aisle is a confidence game
  with good lighting."). Reviewer wanted the technical TLDR blockquote OUT of the reader-facing
  opening — BUT the structure gate requires a `>` blockquote under the hero. Resolution: keep a
  SHORT editorial blockquote ("The detergent shelf sells a feeling of clean. The chemistry
  underneath is small, ordinary, and testable. Separate the story from the job, and the shelf stops
  deciding what you buy.") that satisfies the gate without reading as a chemistry abstract.
- Triad made explicit once: "Chemistry removes the soil. Convenience saves real time and effort.
  Theater makes the product feel effective through scent, color, packaging, and brand."
- Recipe contradiction fixed: "start with a small version" + five-gallon bucket = contradiction.
  Fix: "treat the original recipe as the reference, and run your first batch on towels before good
  clothes."
- Rash line fixed: "watch whether any skin rash clears up without a formula change" is logically
  broken (changing detergent IS a formula change; skin has many causes). Replace with "whether any
  new irritation or residue shows up" — skin symptoms are not an efficacy endpoint.
- Cross-category trimmed to two: "A supplement should name the biomarker it claims to move. An AI
  tool should name the artifact it produces and how success is scored."
- Ending: final substantive paragraph = "The bucket may save money, but the better win is that the
  shelf stops thinking for you." + three questions, then immediately Read Next.

## Process notes

- When Max pastes a reviewer scorecard and says "use the feedback", treat it as binding spec for a
  revision round, then re-run BOTH gates (structure + anti-slop) before export. Final landed 1606
  words (in the 1600-1700 band) after trimming — a hard-water mechanism sentence was added to
  restore length after cuts.
- If Max's feedback lands while a deploy is in flight, `gh run cancel <id>` and re-trigger after the
  rebuild; verify the live hero asset md5 equals the locally-verified file.
- Re-stamp version.json `heroOverlay.text/method/asset` AND all three evals hashes whenever the
  overlay text changes.
