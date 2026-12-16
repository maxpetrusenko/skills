# Hedging & Word-Count Restoration (targeted revision craft)

Session case: 2026-08-14 FINAL revision (v2 -> v3) of the x-hermes-analyst
article — 7 findings (HIGH thesis hedge, F1-F5, REV2-01 word count) applied in
one atomic pass, landed 1627 total / 1565 body words, self-check clean.
Companion to `references/targeted-revision-edit-pass.md` (the edit-pass recipe).

## Word-count restoration by pre-computed deltas (REV2-01 class)

When a revision trimmed the draft under the 1,600-1,700 floor, count each
edit's word delta BEFORE writing (count words in old vs new strings, sum
against the current total) and aim for the middle of the band so the final
count lands in-band on the first pass.

Worked example (v2 1560 total -> predicted 1628 -> landed 1627):

| edit | delta |
|---|---|
| F3 invented tool-list drop | -4 |
| HIGH-1 'never' -> 'not here' | +2 |
| REV2-01a failing-scene degradation texture | +17 |
| HIGH-2 failure-record hedge | +15 |
| F5 design-attribution prefix | +4 |
| F1 inference reframe | +1 |
| REV2-01b decision-framework example | +16 |
| REV2-01c operator/leaf scene texture | +16 |
| net | ≈ +67 |

Expansion placement rules: 2-3 concrete texture spots, zero new claims —
(a) failing-scene degradation (briefs getting thinner over time), (b) a
decision-framework example applying the article's own criteria, (c) operator
scene texture consistent with the documented pattern. Never pad with restated
argument; every added word must be scene-concrete.

## Thesis-hedge patterns (HIGH finding)

Evidence supports structure as a primary/strong factor, not a controlled
comparison ruling out model quality. Hedge without losing the punch:

- Absolute -> case-anchored: 'The model was never the weak point.' ->
  'The model was not the weak point here.' (adds 'here' — claim is about the
  observed case + the failure literature, not a universal law).
- Absolute -> failure-record attribution-preserving: 'Architecture and
  coordination are the binding constraint, and the intelligence ... was
  working all along.' -> 'In the failure record, architecture and
  coordination show up as the binding constraint far more often than model
  capability does. The intelligence ... was usually not the part that failed.'
  (keeps the source-study attribution, hedges the universality).
- Scene-specific callbacks ('The model was never the bottleneck') stay as-is
  when they close the loop to the opening scene — orchestrator may explicitly
  allow them; don't hedge what the instruction exempts.
- Do NOT weaken frozen subtitle/title wording.

## Verification grep set (post-hedge)

- Old absolute thesis string ABSENT + hedged string PRESENT.
- No '10x'; no brand name (decentering greps need word boundaries — substring
  'nous' matches 'asynchronous', etc.).
- Title, subtitle, and ALL headings byte-identical to parent.
- Parent sha256 unchanged; diff contains exactly the finding edits.

## not_but precedent: semicolon contrasts are not corrective cadences

An orchestrator-prescribed semicolon contrast ending in 'is not' ('a price
check or a competitor sweep is a breadth question; a regulatory deep-dive is
not.') reports not_but_count 0 and passes the manual scan — it applies the
article's own decision framework, unlike decorative 'not X but Y' /
'isn't X; it is Y' clusters. Record the reconciliation in the writer-note
self_check so the reviewer can reproduce it (REV-09 class).
