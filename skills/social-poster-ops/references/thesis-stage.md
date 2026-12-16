# Thesis stage — contract, limits, and the live-run harness

Depth for the section in SKILL.md. Applies to any content pipeline that must publish a point of
view instead of a summary.

## Contract

```ts
type Thesis = {
  claim: string;      // judgment, not a headline restatement, not a question
  stakes: string;     // who wins/loses, or what changes for a builder
  falsifier: string;  // what would prove the claim wrong
  confidence: "low" | "medium" | "high";
  evidence: { id; kind: "primary"|"coverage"|"quant"|"reaction"|"counter"; url; title; quote }[];
};
type ThesisResult = { action: "post"; thesis } | { action: "skip"; reason };
```

## Deterministic validation (all must pass)

| check | rule |
| --- | --- |
| claim length | 40-240 chars, one sentence |
| claim shape | not a question, not "this article explains", content-word overlap with the headline ≤ 0.6 |
| stakes | ≥ 30 chars |
| falsifier | ≥ 15 chars |
| evidence | ≥ 2 entries, at least one kind `primary` |
| quotes | ≥ 20 chars each, verbatim from the fetched text |

Failures return the problem list and the generator repairs: up to three agent attempts, each one
re-sending the prompt plus `buildThesisRepairSuffix(problems)`. A `{action:"skip"}` answer is itself a
repairable failure ("a post is required: find the defensible view in the material already provided").
After the attempts the best thesis with at least one evidence entry is returned as `action:"post"`
with `fitClaim()` trimming the claim to the limit; `skip` is reserved for a model that never returns
parseable JSON at all, which surfaces as a loud run failure rather than a missing post.

## Writer integration

`draftHumanPostContent({ thesis })` → `buildHumanPostPrompt(..., thesis)` swaps the neutral goal for
`THESIS_WRITING_RULES` plus a `<thesis-data>` block and keeps "do not add numbers, dates or quotes
that are not in the evidence list". Without a thesis the old neutral contract is byte-identical, so a
disabled flag cannot change existing lanes.

`THESIS_WRITING_RULES` must carry the character budget in the prompt itself (`275 max, aim 180-240`,
lowercase including the first letter, no "For builders," preamble, no links in the body) — the model
does not read the validator.

## Repair and tighten passes

- `buildThesisRepairSuffix(problems)`: "same view, same facts, same quotes, fix only these" — applied
  on every retry of the three-attempt loop, with the accumulated problems of the latest failure.
- `fitClaim(claim)` (generator, final resort only): keep the first sentence that fits the 40-240 band,
  else cut on a word boundary. Never used to invent or pad content, only to land an existing claim.
- `tightenDraft()` in `human-post-writer.ts`: one plain-text rewrite of an over-limit draft (same
  claim, fewer words, no new numbers) before `buildFallbackDrafts` output is used. Check the returned
  `source` field: `"fallback"` means the template wrote the post, not the model.

## Phase D — confirm

`confirmPostAgainstThesis(postText, thesis)`:

- extract numeric tokens from the post (`$`, thousands separators, `%` normalised)
- every token must appear in the joined evidence corpus (claim + stakes + falsifier + titles +
  quotes + urls); otherwise `untraceable`
- reject a raw `http(s)://` in the body and any "see evidence" / "per evidence" phrase

Cheap and hard to fool. It counts digits, not claims — a paraphrase with no new numbers passes, which
is the intended contract.

## Live-run harness (no CI, real model, real sources)

- `vitest.live.config.ts` + `scripts/thesis-live.ts`: one `it()` that imports the real modules
  (`vi.mock("server-only", () => ({}))`), runs `generateThesisForStory` on a story object, then
  `draftHumanPostContent` with the returned thesis and `confirmPostAgainstThesis` on the draft.
- Run against prod model credentials without exposing them: pull the keys from the Coolify env API
  into a `chmod 600` file, `set -a; . ./<file>; set +a`, run, then delete the file. Never echo values.
- On this fleet `node` fetch can abort with "Request was cancelled" while `curl` works; preload the
  https shim with `NODE_OPTIONS="--import file:///<scratch>/fetch-shim.mjs"`.
- Run under node 22 (`~/.nvm/versions/node/v22.22.0/bin`), not the Homebrew node, or native modules
  and the shim behave differently.
- Debugging order when the run skips: log the raw model text first (`extractResponsesText(data)`),
  then the parsed object, then the validation problems. Most "false skip" reports are a payload shape
  mismatch, not a bad model answer.

## Failure modes seen and the fix that belongs in code

| symptom | cause | fix |
| --- | --- | --- |
| skip "claim too short / no primary source" on a good story | gateway returns the Responses shape; parsing `data` directly yields empty fields | parse `extractResponsesText(data)` → JSON |
| evidence urls say "see evidence" | prompt passed a placeholder instead of the real source url | pass `story.link` as `sourceUrl` |
| claim 300+ chars rejected | limits only in the validator | put the limits in the prompt |
| post is generic and `source:"fallback"` | draft broke 275 chars and fell back | `tightenDraft` before fallback |
| invented percentage in the body | writer allowed to add figures | phase D numeric trace |
| every story skipped, scheduler logs `0 posted, N skipped` | `{action:"skip"}` treated as terminal | repair loop (3 attempts) + `fitClaim`, skip only on unparseable model output |
