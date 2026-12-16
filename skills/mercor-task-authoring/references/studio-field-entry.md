# Filling a Studio task form (field entry and verification)

Studio's task page is a single long scroll with a left nav that jumps between cards. The writing
fields are all rich-text (contenteditable) editors, and their AX `value` carries the live text —
which makes readback easy and makes guessing unnecessary.

## Field inventory

| # | Editor | What it decides |
| --- | --- | --- |
| 1 | Opening Prompt | the literal text the model receives — symptom only |
| 3 | High-Level Task Goal | credit surface: every graded case must be named here |
| 4 | Decision Points | judgment calls you expect the model to make |
| 5 | Difficulty & Codebase Understanding | why the problem is hard, read from the source |

Editor 2 (between the prompt and the goal) is an empty/hidden editor — index by position, not by
counting non-empty editors. Nav buttons on the left jump to a card; the run buttons live inside the
cards and read the same regardless of which card they belong to (`Run AutoQC` appears in the
codebase-check card as well), so confirm which card moved before trusting a result.

## The fill loop

1. Write the text to a local file first. Compose the goal as one list — never as a paragraph that
   gets merged into another.
2. Fill one field, then re-read the editor's `value`. Compare length and the last ~60 characters
   against the file.
3. If the readback is short, the write was truncated (`type_text_incomplete`); resend the whole
   string, do not append the remainder.
4. If the readback is long or the tail is wrong, the text landed in a different field or the caret
   was somewhere else. Fix that field before touching the next one: the driver reports
   `effect: "unverifiable"` and types into whatever holds focus.

## What not to do

- **Do not append to a filled field.** The caret position inside a document is not addressable;
  a click on the box's bottom edge frequently resolves to the document start, so the addition
  lands at the top and the field reads as two drafts stitched together.
- **Do not clear a long field keystroke by keystroke unless you must.** One `press_key` call per
  character across ssh is roughly a second each; a 2,000-character field is half an hour of
  deletes. If a rewrite is genuinely required, budget it, and send one `delete` first to confirm
  the value shrinks by one before looping.
- **Do not iterate prose inside Studio.** Every edit costs minutes and each one invalidates the
  automated check. Land each field correct once.

## Reading the automated check

- The card prints `N of 12 checks failed`, a blocking/non-blocking split, and a `Rerun N failing`
  button. Its findings persist from earlier drafts, so stale text referencing a different repo or
  tool is expected until you rerun.
- Rerun, then re-read the count and the finding titles. Treat the split as: blocking = must fix,
  non-blocking = judgment.
- A stylistic flag ("reads as AI-written", "scope too broad") is fixed by rewriting the prose in
  plainer voice — disputing it leaves the flag standing and the run unverified.
- Rerun once more after the final write. A check that predates your last edit is not a passing
  check; the submit button keys off the latest run.
