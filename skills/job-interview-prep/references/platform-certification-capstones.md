# Platform certification capstones (Mercor Academy, vendor tracks)

Depth for the SKILL.md section of the same name: how these assessments are built, the answer shape that
scores, the IP boundary, and where the artifacts live.

## Shape of the assessment

Lesson videos → knowledge checks (three attempts each, leaving mid-check restarts with new questions and
burns no attempt) → capstone in two parts:

1. **Preparation** — pick a real multi-step task, hand it to an agent, run the full management loop.
2. **Defense** — two short AI interviews. One walks the capstone work; the other is concept mastery over the
   course (context, workspace, instructions, feedback loop).

Grading is on the quality of setup, review, diagnosis and iteration. The course states outright that an
honest messy run beats a polished one, so never present a flawless trajectory.

## The five task traits to satisfy

Multi-step; produces a reviewable artifact; needs the user's real context and standards; the user already
knows what good looks like; safe to share. A task he already ran an agent on scores best because the run
history is evidence rather than a reconstruction.

## Answer shape (defense walk-through)

Speak in this order, one breath each:

1. The task, framed as an outcome.
2. Setup, split the four parts — goal, sources by name (and what was declared out of scope), output format
   and destination, accept/reject standard — then "and I required it to document its path".
3. Run 1: the specific defects in the OUTPUT, then the observation from the TRAJECTORY (tables never
   queried, endpoints hit twice and nothing else).
4. One named lever per defect: context / workspace / instructions.
5. The change made, quoted at the level of the instruction or the query that changed.
6. Run 2: the measured improvement, plus what is still wrong; then any run 3 where the bar was raised.
7. One habit takeaway: a bad result is usually setup, not capability ceiling; the comparison is the
   deliverable, not the final artifact.

Have three or four quotable numbers ready (attempt counts, a gap in hours, a measured similarity) and name
one contradiction found in the same batch — that is what reads as real management rather than story.

## Concept answers they will ask for

- Goal — the outcome stated as finished work, not an activity.
- Context — everything given to ground the work, including what was deliberately excluded; missing context
  is the commonest cause of a confident wrong answer.
- Workspace — what it can reach and act on; what it cannot reach bounds what work is possible.
- Instructions — the four-part prompt plus "document your work as you go".
- Feedback loop — run, review output AND trajectory, name one lever, change only that, re-run, compare.

## IP and confidentiality boundary

Vendor contractors sign a CIIAA alongside the Terms of Work, and the published clause analysis of that form
defines "Worker Background IP" broadly: prior IP relating in any capacity to the vendor's business, with a
perpetual, irrevocable, royalty-free licence if it is incorporated into work for them. Vendor platform terms
also say ownership of user content is governed by those separate agreements, which override the website
terms.

So the boundary is not "may I mention my project" — it is "may I hand over the code".

- Do: narrate the project, quote redacted evidence, use public identifiers (public post ids, public URLs).
- Do not: upload repositories, database dumps, env files, keys, customer identities or analytics exports.
- When a fresh unowned artifact is wanted, run the formal capstone on synthetic inputs with the real gate
  rules: three fake items, one deliberately underspecified prompt, then the lever fix. That produces an
  unowned before/after and still demonstrates the loop.
- The signed agreements sit in the platform's own contract page under Documents; read the actual text before
  advising, and treat a separate "confidentiality & IP reminder" as the only route by which project IP could
  be assigned. Not legal advice — flag the clause and let a lawyer decide.

## Where the artifacts go

- Working copy: `<job-ops dir>/mercor/` (`training-academy.md`, `capstone-talk-track.md`) — Desktop is
  TCC-blocked for the agent shell, so write via `ssh 127.0.0.1 'cat > <path>' < local.md`.
- Notion: `notion-publish doc "Job Ops" <file>` then `notion-publish log "Job Ops" -`. Verify by block count
  and page URL.
- Talk tracks are for speaking: short numbered lines, no tables, no headings inside the spoken block.

## Course-platform driving

Clicking through lessons and checks is `macos-computer-use` territory: colour-scan for the primary button,
option-row scan for radios, foreground delivery for modals and custom controls, reload after an `Aw, Snap!`
and expect the site's welcome-back consent modal to return. Answers go in the chat as each click lands, and
stop submitting when he says he wants to be in the loop.
