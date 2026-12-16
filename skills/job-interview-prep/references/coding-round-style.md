# The code he types in a round

Style Max uses for live coding and for the drills that rehearse it. Every rule is one he has asked for or
corrected toward; apply them without being reminded.

## Contract before code

Say the contract out loud in four clauses before typing: signature, units, invariant, and what is out of scope.
It costs 20 seconds and lets the interviewer correct the scope before the clock is spent, and it reads as senior
the moment it lands. Then type the signature and the return before the body.

## Typing order for an empty stub

signature → accumulator and return → data structures → the loop → branches in operation order. Reason: the
shape is on screen early, so a follow-up question lands on a file that already answers it.

## Rules

- **Names carry units.** `amount_cents`, `ttl_seconds`, `expires_at`, `window_start`. Not `amount`, `ttl`, `expiry`.
- **One verb per function, guard clauses over nesting.** Reject the invalid case on the first lines, then let the
  happy path run unindented. A three-deep block is a re-write, not a style opinion.
- **Comments say why.** The comment states the constraint or the reason for the unusual line, never a narration
  of the code below it.
- **Boundaries explicit, and named aloud.** Half-open or closed window, tie direction on rounding, empty input,
  single element, the maximum value. Pick the convention, say it, then encode it.
- **Money is integer cents with half-up rounding at the boundary.** `(amount_cents * 29 + 500) // 1000 + 30`. Float
  plus `round()` is ties-to-even and produces the one-cent gaps the grader's sample finds.
- **Choose the structure for the access pattern, not for prestige.** A single membership question is
  `arr.includes`; a `Set` built for one lookup costs more than the scan it replaced. Say that reasoning out loud
  and it scores.
- **No debug prints in a submission.** On HackerRank stdout goes nowhere useful (`main()` writes to
  `process.env.OUTPUT_PATH`), and a stray `console.log` corrupts output on other platforms.

## Verify before handing over

Samples, then the four edge classes (empty, single, no-answer, all-answer), then one large input with a
millisecond number. Quote the timing — "0.02ms at n=100k" is a claim; "linear scan is fine here" is an opinion.

## Close by naming the ceiling

One or two lines on what this does not handle: per-worker cache state, no backpressure, single-timezone input,
O(n) memory where a streaming pass exists. Volunteering the weakness scores; defending the polish costs points.
