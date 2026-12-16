# Reviewer feedback adaptation + the `rather than` anti-slop trigger (2026-08-21)

Session: psychedelic v8 revision (A Thirty-Minute Psychedelic Is Perfect for an Impatient Market), applying an external reviewer's scored feedback (8.9/10, target 9.4-9.5). Two durable lessons.

## Lesson 1: the anti-slop `not_but_count` ALSO trips on `rather than`

The checker's corrective-contrast detection now catches, in addition to comma-not (`X is Y, not Z`), semicolon contrasts (`X is real; Y is not`), and paragraph pivots (`The lesson isn't X. It's Y`):

- `X is Y rather than Z` — verified 2026-08-21: reviewer-suggested "SPRAVATO is an operational template rather than a pharmacological one" tripped `not_but_count=1` on an otherwise clean pass.

Any contrast form that replaces one thing with another on a binary axis is a corrective construction under Max's contract, even when it does not use the literal word "not". Treat `rather than`, `instead of`, and `X, not Y` as the same family when reviewing.

## Lesson 2: apply reviewer rewrites by MEANING, not verbatim

External reviewers (Max pastes scored reviews from an external grader, e.g. the "reviewer as 4th package" pattern) write in em-dash-heavy, corrective-contrast prose that VIOLATES Max's stricter article contract. Do NOT copy their suggested sentences verbatim into the article. Their meaning is the spec; the phrasing must still pass the anti-slop gate:

- Convert reviewer em dashes to periods/commas.
- Rewrite `not X. It is Y` as an affirmative statement.
- Rewrite `X rather than Y` affirmatively.
- Fix comma-not forms in their text too.

### Worked examples (psychedelic v8)

1. Reviewer suggested: "SPRAVATO is not a direct pharmacological template for 5-MeO-DMT. It is an operational template: a psychoactive treatment delivered under supervision inside a reimbursable clinic workflow."
   Shipped: "SPRAVATO is an operational template for what supervised dosing looks like inside a reimbursable clinic workflow. The comparison is about care delivery, and it does not imply the two compounds act alike."
   (Preserves the reviewer's point — operational template, not pharmacological equivalence — with zero contrast constructions and zero em dashes.)

2. Reviewer text: "That timeline is an official's estimate about access goals, not a commitment from the FDA about approval timing..."
   Shipped: "...separate from any FDA commitment about approval timing..." (comma-not → affirmative).

3. Reviewer suggested em-dash-heavy closer; shipped as two plain sentences: "A thirty-minute drug may fit the clinic calendar. The patient still has to fit inside the system built around it."

### Other reviewer themes that shipped cleanly (psychedelic v8)

- Remove "the source report" scaffolding everywhere → direct narrative (the report starts... → "At The Mission Within in Mexico, veterans arrive...").
- Name the transferable model explicitly (the "throughput trap": a shorter drug experience does not automatically mean a shorter episode of care) + pull-quote the core sentence.
- Caveat extraordinary numbers IN THE SAME SENTENCE before readers bank them: "In the same small, uncontrolled cohort, individualized dosing produced an 87.5% Day-8 remission rate, an eye-catching result that cannot yet tell us how the treatment compares with placebo or existing care."
- Replace unsupported harm claims with risk formulations: "patients get hurt" → "the risk is that the session becomes scalable faster than the care around it."
- Attribute current-policy claims tightly; separate an official's access-goal estimate from FDA approval timing.
- Keep company names that are SUBJECTS of the business narrative (atai, Beckley, GH Research) — the no-author-name rule targets source creators/presenters, not subjects.
- Record external reviewer scores in version.json: rating, reviewerRating, tags from the reviewer's pick.

## Gate result after the pass

`anti_slop_check.py` on the shipped v8: em_dashes 0, not_but_count 0, glue_pivots 0, stock_language 0, direct_answer_blocks 0, short_sentence_ratio 1.2%, 1,733 total / 1,685 body words (in band). Verified local preview via serve-preview.sh; no Pages deploy (desktop rule).
