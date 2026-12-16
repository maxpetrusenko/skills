---
name: medium-article-generator
description: Generate, revise, validate, format, or prepare Medium articles using Max's local corpus and automation packages. The shared V6 framework is the editorial authority; this skill owns generator and corpus operations.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [medium, article-generation, writing, automation, corpus, images]
    related_skills: [medium-article-from-source, medium-article-pipeline-ops, medium-revision-ops]
---

# Medium Article Generator

This skill connects the local generator, article corpus, research artifacts, and
asset workspace to the shared editorial workflow. It is not a generic writing
checklist and it does not define a second article framework.

## Canonical framework

Before generation or revision, resolve and read the framework in full:

```text
Path.home() / "Desktop/Projects/medium-automation/FRAMEWORK.md"
```

The current host path is
`/Users/maxpetrusenko/Desktop/Projects/medium-automation/FRAMEWORK.md`. Use
`medium-article-from-source` for source intake, `medium-article-pipeline-ops` for
export/state/deployment, and `medium-revision-ops` for package revisions. Invoke
`/generate-article` for Medium drafts when that command is available so the run has
an explicit invocation marker and review artifacts.

The generator must not impose a source quota, minimum word count, fixed story
architecture, summary block, title formula, rhetorical ending, obsolete heading or
blockquote format, or automatic numeric score target. Review feedback informs a
holistic revision; it does not turn the generator into a score-chasing loop.

## Local corpus and required intake

Use the real local projects when present:

- `/Users/maxpetrusenko/Desktop/Projects/medium-automation`
- `/Users/maxpetrusenko/Desktop/Projects/medium-social-distributor`
- `/Users/maxpetrusenko/Desktop/Projects/Medium`
- `/Users/maxpetrusenko/Desktop/Projects/social-poster/data/article-workspace/articles`

Read `~/.hermes/state/medium-article-corpus-manifest.md` before selecting historical
style or an existing article. Inspect the source package, related articles, and
research artifacts rather than relying on a generic prompt or a title alone.

## Generation workflow

1. Confirm the source type and read the supplied transcript, URL, notes, interview,
   or draft fully. Preserve provenance and missing-source details in private
   artifacts.
2. Load the V6 framework and build a research brief around the reader's unresolved
   question. Browse and inspect original evidence before drafting; keep an evidence
   ledger and research delta for material factual claims.
3. Generate the draft in the structure the evidence needs. Keep examples honest,
   claims scoped, attribution clear, and citations inline. Use the framework's H3
   subtitle, inline code, fenced blocks, simple lists, and no-table contract.
4. Run unslop, then a separate prose semantic reviewer. The reviewer reads every
   reader-facing surface and gives exact passages and direct rewrites for semantic
   issues. Apply useful corrections and recheck the complete final file.
5. Treat visuals as a separate production step. Store source or generated assets,
   provenance, permission/license, crop, dimensions, and captions in the package.
   Do not describe a generated visual as a source frame.
6. Hand the exact final file to pipeline operations for V6 formatting verification,
   export, preview, hash, and authorized deployment proof.

## Full-gate generation (single pass, not prose-then-patch)

A "run article" request means the FULL medium gate in ONE pass. Do not generate prosefirst and add presentation elements later. Every generated article package MUST include, in the same pass:

- `## Title` (H2) and `### Subtitle` (H3) immediately below it.
- Hero image. **Topic-only run with no source video:** the hero is a licensed Wikimedia Commons record from `article_evidence.resolve_hero_image(<manager-root>, "<2-4 word query>")`, written to `hero-image.json` and injected with `inject_hero`. The publish step refuses a package without that record and its exact credit line, a self-made diagram never substitutes, and stock or a generic photo is not an option; screen the chosen image before committing, because a query word returns buildings and documents that are topically wrong at feed size. **Run with a source video:** a real documentary FRAME extracted from inside the video, NEVER the video's default thumbnail/poster. The channel thumbnail is usually the presenter/talking-head with baked-in overlay text (e.g. "BEWARE!") — that is an author-face hero, not an article hero. Procedure: download the video (`yt-dlp -f "bv*[height<=480]+ba/b[height<=480]" -o /tmp/v.mp4 <url>`), build a contact sheet (`ffmpeg -i v.mp4 -vf "fps=1/20,scale=320:-1,tile=11x6" montage.jpg`), scan it (vision) to locate on-topic NON-presenter panels, extract the chosen timestamp at full size (`ffmpeg -ss <t> -i v.mp4 -frames:v 1 hero.jpg`), scale to 1280x720, and screen the result again to confirm no presenter face is the main subject. Save at `assets/hero.jpg`. A sourced frame needs no overlay; only generated images need the centered-overlay + Luna verification entry.
- A TLDR blockquote: `> ` one-paragraph summary immediately after the hero image. Never phrase it as "Direct answer".
- The AI disclosure line sits right after the TLDR as one italic paragraph (`*I build agents for a living, and one of them drafted this. The opinions and the edits are mine.*`; the pipeline adds it, title JSON may set `disclosure_variant` to `long`, which lists only steps that really happened). The TLDR, hero caption and subtitle must use new wording that does not restate body sentences: no shared run of 6 words with the body and under 20 percent shared 4-grams; the write pipeline rejects a restating TLDR.
- Bottom footer: `---` + `Read next: [<related published article title>](<url>)` + `---` + the Max Petrusenko author bio (writes about <topic>... Read more on Medium / X / LinkedIn) + a first-person sharing "pass it on" line.
- Inline-link citations near the claims (the V6 format has NO bottom Sources/References section).
- Pass `verify-medium-v6.py` AND `medium-narrative-gate.py` at the end of the SAME run. The narrative gate requires a concrete cold open (first paragraph: a scene word OR digit/$/%/'is|was|were', never meta like 'this article will') AND an early spine/tension sentence (a but/yet/however/the tension/the problem is/what makes this/why does/how can/despite clause within the first 3 paragraphs and <=250 words). The earlier "all passed" claim was format+presentation only; the narrative gate caught 7 failures that all needed a spine sentence, so treat it as mandatory, not optional.

Why: omissions here surfaced as gate failures that required a second presentation pass. Bake the required field list into the generation prompt so one invocation produces a gate-eligible package.

## Package shape

Preserve the corpus shape when writing into `medium-automation/articles/<slug>/`:

```text
articles/<slug>/
  overview.md             # optional package metadata
  article.md              # current working draft when used by the package
  article-medium.md       # Medium-ready artifact when transfer is prepared
  evidence.json           # research findings when available
  research.json           # optional research detail
  workflow.json           # workflow and proof metadata when available
  rating.md               # optional review notes, never the editorial authority
  transcript.md           # source transcript when applicable
  assets/                 # selected source or generated assets
```

Keep review artifacts, source maps, prompts, diffs, and state files outside the
reader-facing article. Keep article metadata synchronized with the exact final hash.

## Generator and runtime notes

The maintained API workflow lives under `api/src/jobs/article-generator.js` and its
source resolvers. Inspect the current implementation before using an API route.
Never route article writing or review through `/api/articles/generate-streamlined`
or another legacy streamlined endpoint with embedded editorial prompts or gates.
Use the source skill, the full canonical framework, and the required V6 verifier;
legacy API surfaces may remain for status or transport inspection only until they
are migrated. Legacy wrappers such as `scripts/create-article-local.js` may
reference removed modules; do not assume they work. Run the repository's own tests
and focused type or build checks when changing runtime code.

Social Poster generation controls and filesystem workspace notes under `references/`
document UI/runtime behavior, artifact placement, and provider forwarding. They are
operational references; the V6 framework remains authoritative for article prose.
Read the applicable references when working on:

- `references/social-poster-article-generation-controls.md`
- `references/social-poster-article-fs-workspace.md`
- `references/social-poster-article-hero-images.md`
- `references/social-poster-youtube-draft-ingest.md`
- `references/social-poster-post-generation-pipeline.md`

## Social distribution and authorization

Use `medium-social-distributor` only after article generation and review. Dry-run
queue and preview commands are safe. Publishing or scheduling social posts requires
explicit confirmation and must remain in the draft-only or authorized distribution
lane. Never use a social skill to silently rewrite the article body.

## Secrets and verification

Never print secret values; record only required key names and presence. Keep local and
production configuration aligned when a runtime change needs new keys. Before
handoff, verify the source folders, manifest, evidence, current article artifact,
selected assets, V6 formatting proof, and the exact preview or transfer state. Do not
claim publication or measured engagement from generation, review, or deployment logs.

## Write pipeline (integrity + anti-fingerprint)

APPLIES ONLY when the directory `/Users/maxpetrusenko/work/social-poster-fg/scripts/write_pipeline` exists on the current host (Max's Mac). If it does not exist (for example the maxiclaw cron), skip this entire section and run the flow above unchanged.

Additive. Every rule above (hero frame procedure, TLDR, footer/bio/Read next/pass-it-on, title rules, formatting, inline-link references, V6 framework, unslop) stays in force. This section maps that flow onto the deterministic CLI, which owns stage state, hash-bound artifacts, gates and metrics. Semantic work stays with the agent (Sonnet via `claude -p`, subscription only). Never hand-run gates, edit state files, or lower a gate to get a PASS.

Run from `/Users/maxpetrusenko/work/social-poster-fg`:

```bash
WP="env UV_NATIVE_TLS=1 HTTPS_PROXY= HTTP_PROXY= python -m scripts.write_pipeline"
# gateway steps (claims gate, review, critic, fpverify, integrity): doppler run -p api_keys -c dev -- $WP ...
$WP init --package <articles/slug>; $WP next|status|begin <stage>|submit <stage> --file F [--report R] --package P
```

`begin` output is authoritative for stage names, inputs and spec. Exit codes: 1 rejected (fix, resubmit), 2 upstream missing, 3 NOT_READY, 4 BLOCKED (retry later, never self-grade), 5 QUARANTINED, 6 FINAL.md edited after PASS (`revalidate`).

### Single-pass rating (when the controller allows only one rating call)

The external rating is often the last action of a run and cannot be repeated, so the prose must be clean *before* it. Three failures cost a run:

- **Deny-then-assert sentences survive the deterministic gates.** `anti-slop` scores 0 on "The post itself did not change: the whole difference sits in the rule that converts the hour", while a rater reads it as the banned corrective-contrast family (`X was never the issue. Y was.`) and returns `semantic: revise`. Before rating, read every paragraph for a negated candidate followed by a relocated cause, and also for openings such as "Neither A nor B settles ..." followed by "The implementation chooses". State the positive fact directly. The same pass should check that every restated rule carries its own inline link in that sentence, not one sentence earlier.
- **The rater's YAML can be invalid.** An unquoted `issue:` scalar containing a colon (`...the banned kind: it negates...`) breaks `yaml.safe_load`. Parse it line by line, then re-emit with `yaml.safe_dump`; never retype verdicts or findings, and never drop a gate it returned.
- **List the URL form the article actually links to.** A saved `rfc3339.txt` does not satisfy a manifest check against `https://www.rfc-editor.org/rfc/rfc3339#section-5.6`. Add the info-page URL as its own manifest entry (or link the saved form), so every citation resolves to a listed source.

When a rating returns `revise`, leave the rated bytes untouched and report the block with the exact remedy. Editing the article after rating produces a hash mismatch, and editing plus a second rating breaks the single-pass rule; both are worse than an honest `BLOCKED`. Scope: that rule is for write_pipeline runs, where the rating is terminal. In the engine-B weekly runner a blocked gate means the package cannot publish at all, so the correct move is to fix the structural findings, write the next `article-vN.md`, and bind a fresh `rating-vN.yaml` to it — the pipeline's own healer does exactly that. Never re-roll identical bytes to move a score; do change the bytes when the finding is real.

### Flow mapping

1. research/sources (`source`, `research`) -> evidence and claim map (`research`) -> angle (`angle`, then `outline`): the contribution test, "what does this add beyond a summary?".
2. `brief` (`run brief`): read it, then paste its `generation_prompt_block` verbatim into the draft, editorial and voice prompts. `draft`, `editorial`, `voice` reports must carry `{"brief_sha256": <sha256 of the brief artifact>}`.
3. Gated draft (`draft`; full-gate single pass as above, TLDR and cold open included) -> `validate` -> `editorial` -> `voice` -> `antifp` (`baseline`, `try` per local edit, `finish`) -> Medium review (`run review`).
4. Title (`title`) plus the TLDR -> images (`images`) -> critic (`run critic`) -> repair (`repair try`, then `repair done`; fresh critic if content changed) -> `fpverify` (`run fpverify`) -> integrity (`run integrity`) -> hash (`run hash`) -> package (`run package`; `finalize` runs integrity, hash, package, stop). Package renders hero + TLDR + body + footer (Read next + author bio + pass-it-on).
5. After `run stop`, continue with step 6 of the main flow above: hand FINAL.md (the exact hashed bytes; strip the NOT READY banner only in the export copy, never in FINAL.md) to `medium-article-pipeline-ops` for V6 formatting verification (`verify-medium-v6.py`), Medium preview export and preview verification. This applies to READY and NOT_READY packages alike, so Max can review a Medium-formatted copy; a NOT_READY export keeps its status in the report. Run every stage straight through without pausing for confirmation; stop only at the final review handoff or a terminal gate state. Report package path, final hash, preview path, route recommendation, remaining fingerprint signals, author opportunities. Never publish, schedule, or touch Medium.

### Human input (stage `human`, between `angle` and `outline`)

The only accepted source of first-person experience besides captured author-kind sources. Every "I tested / I've seen / in my experience" sentence must trace to the author's answers (2+ shared content words, and every number and name present in the answers) or the article fails the guard. `begin human` prints the 3 questions: one real experience with specifics, the author's opinion, one concrete detail or an outline.

- Interactive mode: ask the 3 questions in chat and wait for the reply. A voice note is transcribed, the transcript is saved inside the package (for example `transcripts/voice-1.txt`) and submitted as `method: "voice"` with `transcript_file`. Submit `{"status":"answered","answers":{"experience","opinion","detail_or_outline"},"outline_supplied":<true only if the author gave the outline>,"method":"text|voice","asked_at","answered_at"}`.
- One-shot or cron: run `$WP human ask --package P` (writes `<pkg>/HUMAN_INPUT.md` with the questions), submit it unchanged (`submit human --file <pkg>/HUMAN_INPUT.md`, which records `no_answer`) and continue; the brief sets first person to 0 and the draft carries no first-person experience. Never invent an answer. A late `submit human --file HUMAN_INPUT.md` marks `outline` and everything after it STALE (one rework per stage). `WRITE_PIPELINE_HUMAN=require` ends a `no_answer` with exit 4 BLOCKED_INPUT instead of continuing.

### Submit schemas

UTF-8 files inside the package. JSON stages take an object; text stages take Markdown plus `--report` JSON where stated.

- `research`: `claims[]` with `id`, `claim`, `status` (`supported|attributed|inferred|unresolved`), `evidence[]` with `url` or `source_id` plus the `passage` actually inspected. `supported`/`attributed` without both is rejected.
- `validate --report`: `{"checked":[{"claim_id":"c1","verdict":"supported"},{"claim_id":"c7","verdict":"omitted"}],"removals":[{"text":"<exact sentence>","reason":"unresolved c7"}]}`. Every claim id exactly once; every `unresolved` claim is `omitted`/`removed` and not asserted in any wording.
- `draft`/`editorial`/`voice --report`: `brief_sha256` as above. `editorial` and `voice` also `{"unslop":{"applied":true,"prose_checker":"ran"}}` (`"unavailable"` only if disclosed), optional `removals:[{"text","reason"}]` (exact reference sentence, really gone; a link-bearing sentence cannot be cut).
- Fingerprint gate (social-poster-fg hosts only): `WRITE_PIPELINE_FINGERPRINT` defaults to off. Off: no fingerprint rejections at submit, run `antifp baseline` then `antifp finish` (no try loop), `run fpverify` finishes without repair rounds; signals are reported in PACKAGE.md, never blocking. Set `WRITE_PIPELINE_FINGERPRINT=on` to enforce the rules below.
- `antifp`: `try --file F --signal S` with S in `template_hits|em_dash_per_1k|repeated_ngram|one_sentence_para_excess|transition_excess`; max 3 blocks per try, 12 attempts; kept only if signal and composite improve and the edit guard and claims gate pass. NOT_READY if `template_hits` >= 4 or composite >= 18.0.
- `title`: `{"candidates":[>=10], "pick", "rationale", "subtitle"(<=140 chars)}`; no em dash, corrective contrast, clickbait or reveal-question. Furniture fields (in the title JSON): `tldr` (required; one-paragraph summary, never phrased "Direct answer"; claims-checked against the body), `read_next` `{"title","url"}` (a real published medium.com article; never invent one; omit if none, which records an AUTHOR OPPORTUNITY), `pass_it_on` (first-person sharing line), optional `disclosure`. The bio is read verbatim from `medium-automation/bio.md`; the footer is frozen.
- `images`: a hero is required: `placement: "hero"`, `path: "assets/hero.jpg"` (JPEG, at least 1280x720), `method: "frame"|"generated"|"licensed"`. A `frame` hero needs `source_url`, `timestamp` and `presenter_face: false` (use this skill's frame procedure above); `licensed` needs `source_url`; `generated` needs provenance.
- `images`: per image `id`, `path` (in package), `purpose`, `placement` (`hero|after:<heading>|after-paragraph:<n>`), `method`, `provenance`, `license`, `caption`, `alt` (10-220 chars); `sourced` needs `source_url`; hero >= 1200x600; or `waived_reason` with an empty list. Hero follows the frame procedure above (documentary frame from inside the source video, no presenter face). A generated image needs provenance and the overlay + Luna verification entry.
- `repair try --file`: full revised candidate; may add a sentence only if it restates a supported/attributed claim already in the ledger, with no new number or link and no invented experience. 3 rejections = NOT_READY.
- `repair try --file F --report R` with `R = {"mode":"whole"}`: one whole-article voice pass, allowed once per run (try it first). Fix every open major finding plus the detector pattern list (`detector_patterns_block` in the brief) in that single pass, with the full guard chain (edit guard, rewrites, added-sentence checks, claims gate, experience trace) unchanged. Every repair mode is rejected if the candidate's fingerprint composite or its advisory pattern total rises above the current candidate's.

### Rules

- Fact hierarchy: factual > source/link > semantic > quality > voice > fingerprint. Never trade a fact, source, link or meaning for voice or fingerprint gain.
- Never fabricate experience, quotes, sources, credentials, numbers or results. A real gap (no first-hand data, unresolved claim, thin angle) becomes an AUTHOR OPPORTUNITY in the artifacts, never invented text.
- Critic budget: 3 per run, no reset (not after repair, rebase, revalidate or rework). Upstream rework: 1 per stage. Major finding open after round 3 = NOT_READY.
- Fingerprint work uses our own metrics only; never target a third-party AI detector or conceal a required disclosure.
- Long gates may exceed 10 minutes: run in background, log in the package, poll `status`; a timeout is never a PASS.
