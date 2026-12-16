# Review-fix application: accuracy + never override the structure gate (2026-08-25, monster-head + oligarchy)

Session lessons from finalizing two human-reviewed articles (monster-head v16→v17, oligarchy v13→v14). Applies to any "apply the human review's final-pass fixes" run in the Medium pipeline.

## 1. Never override the mandatory structure gate — expand the blocker element.

- monster-head v16 shipped with an `updateModeNote` reading "Single structure-gate check overridden this round: TLDR word count (17)... not changed." A prior worker WAIVED the gate instead of fixing it.
- The blocker was the TLDR blockquote being 17 words (below the 25-90 band; the ideal is 40-60).
- Correct fix: expand the TLDR blockquote into the 40-60 band while keeping the reviewed line verbatim as its closing sentence. e.g. 17-word deck -> a ~53-word blockquote that opens with the thesis and closes on the exact reviewed sentence. The gate then genuinely passes (exit 0).
- Discipline: when the gate fails on an element Max's review scored highly (e.g. a subtitle/deck line), FIT it into a longer TLDR, never waive the check. A PASS-by-expansion beats a PASS-by-override.

## 2. A reviewer's suggested phrasing can be factually wrong — re-verify against the source before adopting.

- The human reviewer's suggested subtitle line for oligarchy was "A stolen briefcase exposed the real advantage of extreme wealth..." but the source scene is files COPIED from a briefcase left in an apartment — nothing was stolen.
- Adopt the review's INTENT (open on the briefcase, connect it to the thesis) but check the specific facts it names against the actual narrative. The strict GPT-5.6 cross-check will (correctly) flag the mismatch ("subtitle says stolen but the body never describes a theft").
- Reconcile subtitle↔body framing so they agree. In this case: "A briefcase of copied files exposed..." (accurate) instead of "A stolen briefcase..."

## 3. Frame an interpretive causal chain explicitly — don't assert it as demonstrated fact.

- The strict cross-check flags causal chains asserted more than demonstrated. When the article's central spine is an interpretive model (e.g. "wealth -> opacity -> defense -> leverage -> friction"), add one hedge sentence making clear it is a model for how the system tends to distribute access, not a law every case obeys. The gate tolerates the model; it rejects an unhedged universal claim.

## 4. Exporter arg traps (tripped the first run).

- `--package` expects the FULL relative path `data/article-workspace/articles/<slug>` — passing just `<slug>` fails with "Article file not found: .../social-poster/<slug>/article-medium.md".
- The default `--article` is `article-v12.md`, so ALWAYS pass `--article article-medium.md`.
- Pass `--site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs` on the mini (the default main-Mac path fails EACCES).
- Export writes to `<site-root>/public/medium/<slug>/index.html`; serve locally via `scripts/serve-preview.sh <slug>` (port 8765).

## 5. GPT-5.6 strict score is numerically unstable — trust the qualitative text.

- On The same file it read 4.0, 7.4, and 84/100 depending on prompt scale-framing (0-10 vs 0-100). Force "rate on a 0-10 scale" in the prompt.
- The Responses API returns the text at `output[-1].content[0].text` (type `output_text`); the JSON can be wrapped, so extract `text[text.find('{'):text.rfind('}')+1]` before `json.loads`.
- Never rely on the number to satisfy a gate (it grades 6.4-8.2 and won't grant >=9.5). Use the qualitative `issues`/`strengths` as the actionable signal.
