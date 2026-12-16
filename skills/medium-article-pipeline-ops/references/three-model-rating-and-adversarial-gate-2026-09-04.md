# Three-Model Rating, the GPT-only Adversarial Gate, and the TitlePromise fix (2026-09-04)

Session notes from running the full gate + 3-model rating on a video-derived synthetic essay
(`youtube-simple-question-socialism-couldnt-answer-mMHyhneAxXY`). Captures two mistakes I made
and the fix that actually moved the score, so a future agent does not repeat them.

## Use the pipeline's THREE-MODEL tool, not an ad-hoc script

When the question is "is it rated by X / Y / Z? + use what's better," run
`medium-three-model-feedback.py` — the pipeline's real fan-out. Do NOT hand-write a client.

```bash
doppler run -p agent-stack -c prd -- \
  python3 ~/.hermes/skills/content-publishing/medium-article-pipeline-ops/scripts/medium-three-model-feedback.py <article.md>
```

- Models it calls (different from the adversarial lane): Gemini `gemini-3.8-flash`, GPT `gpt-5`,
  DeepSeek `deepseek-chat`. (My ad-hoc run used `gemini-3-flash-preview` + `gpt-5.6` — wrong models.)
- Prompt: "rate 1-10, name what gets it to 11/10, be concrete (name the sentences/paragraphs)."
- Writes each raw response to `evals/feedback-<model>-<sha8>.md`; does NOT synthesize/merge.
- Self-fetches `OPENAI_API_KEY` / `GEMINI_API_KEY` / `DEEPSEEK_API_KEY` from doppler `agent-stack/prd`;
  needs at least 2 of 3 to respond (else BLOCKED).
- The first-run editors on a decent-but-unpassed piece returned GPT 8, Gemini 6.8, DeepSeek 7 —
  all "revise"-noted against the strict gate even though they look generous.

## The adversarial gate is GPT-5.6-ONLY — it will never "pick up 3 LLMs"

`medium-adversarial-gate.py` deliberately whitelists ONLY GPT-lane scorecards. `find_scorecard()`:
- keeps files whose name contains `gpt56` / `gpt-56` / `gpt5.6` AND carry GPT markers
  (`titleSpoilsTwist`, `mustFixBeforeMedium`, `titleCandidates`, `whatMakes10`, `evidenceDiscipline`);
- explicitly REJECTS Gemini / DeepSeek / Opus `rating-vN.json` scorecards.

So adding Gemini + DeepSeek rating lanes does NOT let the article pass the gate. To answer
"what do all three say," aggregate the three scorecards yourself (median overall + verdict
consensus). On this piece GPT 6.4 / Gemini 7.1 / DeepSeek 5.0 = median 6.4, verdict consensus
`{revise}` → still NOT pass-published. Adding models confirms the strict grader; it doesn't rescue.

## PITFALL: never leave stale scorecard backups in `evals/`

`find_scorecard()` globs/greps the `evals/` dir for `gpt56*`. If I copied the prior scorecard to
a `gpt56-rating-vN.old.json` for a before/after comparison and left it in `evals/`, the gate picked
the STALE file — reporting a phantom `titleSpoilsTwist=True` and stale evidence/image numbers.
Fix: move any comparison backups to `/tmp`; keep exactly ONE matching-articleHash `gpt56-*` scorecard
in `evals/` before running the gate. Re-run the gate after cleaning to get the real verdict.

## TitleClaimMatch is the dimension that answers to the TITLE's promise

The GPT adversarial scorecard's `scores.TitleClaimMatch` (and, secondarily, `Evidence discipline`)
measure whether the body actually delivers what the title+subtitle promise. On this piece:
- Title "Two Grocery Stores, Twenty Minutes Apart" promised a precise two-store comparison the body
  never sourced → TitleClaimMatch 3.0 (and it dragged the whole score down).
- Retitle to a thesis the body DOES deliver + thread it as the throughline → TitleClaimMatch 8.7.
So a low TitleClaimMatch means one of two fixes: (a) retitle to an honest claim the body supports,
or (b) make the body actually deliver the title's promise by keeping it as the case study through
EVERY section (open with the promised scene, return to it in the middle and end). (b) is the
higher-scoring move when the title is strong — the holistic rewrite below.

## Holistic rewrite (not patch-transplant) is what moves the score

Per the main SKILL's THREE-MODEL step: feed the article + ALL feedback files to ONE drafting pass
and compose a fresh whole piece in one voice. Do NOT splice suggested sentences out of the feedback
files. On this piece the patch-vs-holistic result was decisive: one holistic rewrite (v10) lifted
GPT 8→8.7, Gemini 6.8→7.0, DeepSeek 7→8, fixed TitleClaimMatch 6.5→8.7, and kept structure PASS /
in-house 9.0 READY. The rewrite did exactly what all three editors asked: kept Berlin as the case
study (open on the scene, thread it into "How a Plan Decides" and "Why a Plan Cannot Hear the Cart",
elevate the Trabant to a case-study paragraph, land the ending back on Berlin), cut the feudal-manor
and Nordic digressions, and dropped the hedging qualifier in the ending.

## 3-model consensus floor on a video-derived synthetic essay

For an essay built on a YouTube video + secondary sources (no original reporting), all three strict
editors floor the SAME two dimensions, and neither is fixable by prose:
- **Image** (GPT 4 / Gemini 3 / DeepSeek 2): the body frames are real source frames (video-source
  no-stock rule), and they read as generic/stock-like to every model. Better archival imagery is
  FORBIDDEN by the video-source rule. So Image < 6.0 is a rule-conflict, not an edit gap.
- **Evidence discipline** (GPT/DeepSeek ~3-4; Gemini is anomalously generous at ~9): needs primary/
  archival sources + at least one documented counterexample on each side = original reporting. A
  synthetic essay can't reach Evidence ≥7.0.
So a video-derived synthetic essay CANNOT clear the adversarial evidence+image floors. Options: invest
in the reported-case rework, ship as a clearly-labeled analysis essay accepting a lower evidence
ceiling, or park (Max's strict-gate-fail rule = park, don't ship).

## Don't re-run the deterministic gate on an unchanged file

Re-running the structure/image/audit gates on a file you did not edit returns the identical result.
Re-running only the GPT-5.6 lane on an unchanged file wiggles ±0.2 (it is noisy run-to-run) but the
verdict and the floor failures are stable. When Max asks to "run the gate again" on content that has
not changed, say plainly that the file is unchanged so the verdict cannot move, and that the only
variance is LLM noise — do not burn repeated API/re-runs expecting convergence.
