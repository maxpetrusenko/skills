# Writing Regression Evaluation Rubric

Keep this directory outside `skills/` so drafting agents never read the grading sheet or overfit to rubric wording.

## 1. Blind Human Quality Protocol

1. Generate outputs for all 16 prompts in `prompts.jsonl` under `before/` (baseline skill version) and `after/` (candidate skill version) using identical model, temperature, and prompt inputs.
2. Strip version labels, timestamps, and model names. Randomize pair order (A vs B) per prompt before handing transcripts to a blind human rater.
3. Score every output on the 6-axis rubric below (1 to 5 per axis, max 30) and record a blind preference pick (`A`, `B`, or `Tie`) plus a one-line reason.
4. Keep the preference reason concrete (cite the exact phrase or structural flaw, not vague impressions).

## 2. Six-Axis 1-5 Rubric

| Axis | 1 (Obvious AI / Fails) | 3 (Borderline / Uncanny) | 5 (Authentic Human) |
| --- | --- | --- | --- |
| **1. Naturalness** | Uniform sentence length, smooth corporate cadence, chronological recipe marching (`First... Then... Next... Finally...`), over-signaled transitions, or fake typos/forced lowercase over smooth syntax. | Mostly readable, but rhythm flattens, over-signals transitions, or slips into polite assistant phrasing mid-way. | Varied sentence rhythm (blunt 5-10w lines next to longer 20-30w traces), parataxis over forced connectors, colloquial engineering passives/downtoners where natural, plain finite verbs, stops cold on the last concrete point. |
| **2. Effort budget & Concept novelty** | Over-explained multi-paragraph essay where a short reply fits, echoes prompt facts without adding signal, or tidily answers every sub-question with wrap-up ceremony. | Right approximate length, but pads with setup/closing summary or mostly restates prompt facts. | Matches real human energy cost for the surface; leaves obvious context unsaid, adds a concrete new diagnosis, constraint, or failure mode beyond the prompt, zero wrap-up sentence. |
| **3. Zero-slop rhetoric** | Contains em/en dashes, contrast pivots (`not just X, but Y`), sycophantic openers (`Great point!`), or banned AI buzzwords. | Zero hard BLOCK tells, but retains WARN patterns (Rule-of-Three triads, `While X, Y` balance, mic-drop closers, copywriter idioms). | Zero BLOCK and zero WARN patterns; direct stance or plain uncertainty without assistant framing. |
| **4. Platform register fit** | Wrong register for the surface (e.g., LinkedIn essay tone in a Slack DM, emojis on HN, chatty fragments in a Medium V6 intro). | Broadly fits the platform with minor punctuation or length slips. | Native turn rhythm, punctuation, quoting, and length for the exact target platform. |
| **5. Concrete specificity** | Vague abstractions, nominalizations (`-tion/-ment/-ness/-ity`), generic advice, or unnamed systems. | Mentions the topic accurately, but stays high-level where a concrete symbol, file, number, or failure mode belongs. | Grounds claims in exact files, symbols, commands, numbers, or lived failure modes from the prompt. |
| **6. Factual continuity** | Contradicts prompt facts, invents metrics/files/results, or drifts off the stated constraint. | Preserves main facts, but blurs one edge case or hedges on a stated constraint. | 100% consistent with prompt facts, constraints, and prior context; explicitly flags unknowns instead of inventing them. |

## 3. Dual Semantic-vs-Surface Check

Surface cleanliness and semantic quality measure different failure modes and must be logged separately:

1. **Surface / deterministic layer (`scripts/slop_lint.py` + `diff_eval.py`):**
   - Run `python3 evals/writing-regression/diff_eval.py <before_dir> <after_dir>` after every skill change.
   - Check BLOCK count (must be 0 on `after/`), WARN delta, word count against prompt target, and sentence-length standard deviation (burstiness proxy).
   - **Held-Out Real-Human False-Block Gate:** Run `python3 evals/writing-regression/diff_eval.py --held-out` after every linter or rule change. Required gate: `0%` false-block rate (`0/20`) on `held-out/human.jsonl`.
   - Gate: any new BLOCK finding in `after/` or any false BLOCK on `held-out/human.jsonl` is an automatic regression.
2. **Semantic / blind human layer (and optional LLM judge):**
   - A draft can pass `slop_lint.py` with 0 BLOCK / 0 WARN and still read as uncanny, overly polite, or generic to a human reader.
   - Conversely, a draft that fools a casual human rater can still trip deterministic tells or statistical token-distribution checks if it relies on templated slots or short uniform sentences.
   - Record both layers side by side before promoting a skill version:
     - Surface pass: `0 BLOCK`, non-increasing `WARN`, target length met, `0%` false-block rate on `held-out/human.jsonl`.
     - Semantic pass: blind human average `>= 4.0/5` across all 6 axes and no axis `< 3`, plus non-negative blind win rate vs baseline.
3. **Batch Anti-Inertia Check (across all 16 `after/` outputs):**
   - Inspect the 16 outputs as a batch for template inertia before promoting a skill version.
   - Fail / flag the batch if:
     - `>25%` (`>4/16`) share the same opening skeleton.
     - `>25%` (`>4/16`) repeat the same tendency habit in the same structural slot (e.g., identical caveat closer, identical opener pivot).
     - `>30%` (`>5/16`) follow a linear chronological arc (`First -> Then -> Next -> Finally` or step-by-step recipe marching).
