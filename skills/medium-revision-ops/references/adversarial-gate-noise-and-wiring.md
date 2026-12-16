# Adversarial-gate noise, raw-package wiring, and evidence-floor recipe

All dated 2026-09-04, diagnosed on `youtube-gottman-5-to-1-couples-hqa06hmcayo` (Gottman 5:1).

## GPT-5.6 adversarial verdict is STOCHASTIC and stays `'revise'` — the scorecard registering is the milestone, not the verdict

- The same unchanged file scored **overall 6.7 -> 7.7 -> 7.3**, **evidence 6.3 -> 8.0**, **image 3.0 -> 5.0** across three re-rates. The verdict is a coin-flip centered ~7.4 that almost always returns `'revise'` with a fresh "must-fix" list, no matter how many asks you satisfy.
- The original problem "adversarial gate FAIL (no verified GPT-5.6 scorecard for its hash)" is solved the moment a scorecard registers for the current hash. A `'revise'` verdict is NOT a content defect.
- **Chase the deterministic gates to green + ensure ALL numeric floors pass (evidence >=7.0, title >=7.0, subtitle >=6.0, titleClaimMatch >=7.0); then treat a lingering `'revise'` verdict as soft** (Max/reviewer call wins). Do not loop on the verdict.

## The image floor (>=6.0) is the hardest and is near-unreachable under the no-face rule

GPT-5.6 demands "distinctive, credibly-sourced / human / conceptually-layered" imagery and rejects BOTH:
- an AI photograph (warm hands/coffee scene ~4.0-4.2), and
- a literal data/infographic graphic (a clean 5:1 ratio figure was "glossy AI-infographic", ~4-5).

For an abstract/relationship-style topic with a zero-face requirement, 6.0 is essentially not achievable via generated imagery. Don't loop: when per-file gates are green and overall >=7.5 but verdict is `'revise'` + image won't clear, deploy the noindex **review copy with `--allow-low-rating`** (the review-preview path), not the graded publish path.

## Wire a raw source package before running any gate

A "new article" / "404" / "no scorecard" package is often RAW: just `article.md` + the source transcript, with NO `version.json`, `workflow.json`, `assets/`, or `article-medium.md`. Before gating:
1. Copy `article.md` -> `article-medium.md`. The title must be `# Title` (H1) and the subtitle `*...*` (italic) — NOT `##`/`###` — or the structure gate's title/subtitle discipline fails.
2. Create `version.json`: `title`, `subtitle`, `articleHash` (sha256 of the md), `youtubeId` (slug tail after the last `-`, e.g. `youtube-gottman-5-to-1-couples-hqa06hmcayo` -> `hqa06hmcayo`), `heroOverlay` `{text, asset: assets/hero-overlay.jpg, position: center}`, `heroImage`, `approvedTopics` (5 tags), `version`.
3. Generate a face-free 16:9 `assets/hero-overlay.jpg` with centered overlay text; verify it exists + facecount 0 before the image/structure gates.
4. Fix read-next (must be a verified-live Medium article, not the site root `maxpetrusenko.com/medium/`) and the bio links (canonical: Medium `@max.petrusenko`, X `petrusenko_max`, LinkedIn `max-petrusenko-40574b4a`).

## Evidence-floor recipe (lifts the evidence discipline score 5.x -> 8.0)

- Cite the SPECIFIC primary study: author, year, DOI, sample N, method (e.g. Gottman & Levenson 1992, doi:10.1037/0022-3514.63.2.221, 73 couples, 15-min filmed conflict, coded positive/negative behaviors).
- Add an INDEPENDENT-replication critique that did NOT test the exact metric (e.g. Kim/Capaldi/Crosby 2007 failed to replicate several specific predictors; it did not test the 5:1 ratio directly).
- When the source frames a number as a descriptive average, PRESENT "not a cutoff" explicitly as the writer's interpretation: "Reading it as anything other than a cutoff is my interpretation, not a claim the paper makes." GPT explicitly asks for this.

## GPT-5.6 title discipline: an observational finding does not cause outcomes

A causal-promise title gets flagged and scores lower ("The Ratio That *Keeps* Love From Becoming a Scorecard"). Soften ("The Ratio That *Can Keep*") or reframe as a NON-causal assertion ("The 5:1 Ratio Is a Signal, Not a Scorecard" -> title 8.3-8.7, titleClaimMatch 9.4). Always re-run the structure title check after a retitle.
