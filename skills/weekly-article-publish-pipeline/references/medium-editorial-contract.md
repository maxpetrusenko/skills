# Medium editorial contract -> pipeline wiring

The article QUALITY contract lives in the Medium automation tree, not in the weekly pipeline repo:

- Controller (canonical, read whole before drafting/revising/rating/previewing): `/Users/maxpetrusenko/Desktop/Projects/medium-automation/FRAMEWORK.md`
- Skill router: `skills/medium-writing/SKILL.md`; subskills under `skills/medium-writing/subskills/`
- Formatter/verifier only: `scripts/verify-medium-v6.py`

The pipeline historically invoked the verifier only. Wiring the rest means the draft and review stage instructions point at FRAMEWORK.md and the subskills.

## Framework section -> pipeline stage

| FRAMEWORK section | Owns | Pipeline stage |
| --- | --- | --- |
| 1 Find a question worth answering | provisional angle and reader | strategy |
| 2 Research to discover and verify | evidence ledger, research delta | research |
| 3 Build the article around its evidence | structure, developed examples | draft |
| 4 Write connected, specific prose | prose rules | draft |
| 5 Package the finished argument | title AFTER the draft, H3 subtitle | draft (title last) |
| 6 Review the actual draft | factual + editorial + deletion + semantic | review |

Subskill routing (load only the stage in progress): `medium-storyline` (angle, structure, source decentering), `medium-title-subtitle`, `medium-images`, `medium-bio-read-next`, `medium-research-inline-links`, `medium-rating`, `medium-auto-improve`, `medium-risk-essay`.

## Always-on rules the pipeline must carry

- Keep source provenance from becoming the article's protagonist: source people, channels, transcripts and vendors are PROVENANCE unless a profile/recap/review was requested. Convert recap and attribution boilerplate into direct sourced claims.
- State the supported claim directly. The rejected-premise / preferred-claim contrast family is banned with no exemption for a single occurrence, including paraphrases, sentences split across paragraphs, and lines quoted for emphasis.
- No tables in article copy; convert a comparison to a short bold label followed by simple bullets.
- The subtitle is `### Subtitle text`, rendered as an H3 immediately below the title and before the hero - never a bold or italic paragraph, blockquote, or styled paragraph.
- Finalize the title AFTER the evidence and draft settle.
- Run the deletion pass and the semantic review even when the automated prose checker reports zero findings; a zero count does not prove compliance.

## Rating an article package (per dimension, per version)

Rate each dimension from the actual text of each version, not from the review verdicts:

| Dimension | What it judges |
| --- | --- |
| Title | specificity; subject and supported payoff explicit; stays within what the body proves; length usable in a SERP |
| Subtitle | adds scope, stakes or explanation; names the sources instead of pipeline jargon ("the pages captured for this article") |
| Body | evidence-to-conclusion movement; no repeated thesis; no filler surviving the deletion pass |
| Story | reader journey: is there a question, a subject, a reason to keep reading, or is it an inventory? |
| Hero | relevance to the subject, not only license and attribution |

Report the revision count beside the scores. Non-monotonic improvement is the norm, so name WHICH version is best rather than assuming the shipped one is.
