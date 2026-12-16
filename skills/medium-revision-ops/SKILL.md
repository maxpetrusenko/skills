---
name: medium-revision-ops
description: Use when revising a Medium article package and verifying its assets, preview export, deployment, or authorized Medium transfer. Editorial decisions route through the shared V6 framework.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [medium, revision, preview, deployment, assets]
    related_skills: [medium-writing, medium-article-from-source, medium-article-pipeline-ops]
---

# Medium Revision and Preview Operations

This skill owns revision mechanics and delivery proof. It does not define article
prose, title, subtitle, ending, or acceptance rules.

## Canonical editorial route

Resolve and read the framework in full before changing reader-facing text:

```text
Path.home() / "Desktop/Projects/medium-automation/FRAMEWORK.md"
```

The current host path is
`/Users/maxpetrusenko/Desktop/Projects/medium-automation/FRAMEWORK.md`. The
framework controls research, structure, prose, title/subtitle, formatting, semantic
review, and readiness. Run unslop and require an independent prose semantic review
after each substantive revision. Do not use this skill to chase a numeric rating or
to restore a retired article format.

## Revision workflow

1. Inspect the package, current article version, source/research artifacts, selected
   and candidate visuals, and all state files before editing.
2. Define the revision contract in working notes: factual changes, reader-facing
   goals, affected evidence, asset changes, export target, deploy target, and proof
   markers. Keep unresolved questions explicit.
3. Preserve the source asset pool before cleanup. Record provenance and candidate
   counts; never delete an unreviewed candidate merely to make a package tidy.
4. Make the smallest factual and structural changes that satisfy the framework.
   Update the evidence ledger or research notes when a claim changes. Re-read the
   full draft after local edits so neighboring paragraphs and the closing receive
   semantic review too.
5. Run unslop, then have a separate semantic reviewer inspect all reader-facing text
   for rejected-premise/preferred-claim pairs, concealed question-and-answer reveals,
   repetition, and dramatic sentence stacks. Record exact findings and direct
   rewrites. Apply the useful fixes, then recheck the full file.
6. Screen changed visuals with the configured vision workflow. Record whether each
   image is supplied, generated, or a source frame. Keep captions and alt text
   faithful to what the image actually shows.
7. Compute the final article SHA-256 only after the text and asset set are stable.
   Keep the hash aligned across review artifacts, `version.json`, export source,
   preview, and deployment records. Never carry a review result across a hash change.
8. Run the V6 formatting verifier and export from the current Markdown. Verify code
   blocks, H3 subtitle placement, headings, links, lists, images, fences, tables,
   and reader-visible syntax in the generated HTML. Regenerate preview HTML after
   every article or asset edit.
9. Verify the hosted preview or live URL with HTTP status, final title, article-
   unique markers, expected links, and all image URLs. Check desktop and narrow
   mobile rendering. Report preview readiness separately from Medium transfer,
   scheduling, or publication.

## Review-response compression pass

When Max reviews a finished draft and asks for compression, the numbers he gives are
the spec, and they are predictable: about 10-15% off total words for a dense piece,
and 25-35% off the counts inside a case-study or "what we built" section. He also
names the failure shape directly — a paragraph that lists page, route, test, workflow
and lesson counts turns the article into a repository audit. Procedure:

1. Measure with the pipeline's own counter (`anti-slop-prose-check`'s
   `word_count_total`), before and after. Never estimate by eye, and never pad to
   reach a band.
2. Cut inventory that proves rigor but does not advance the argument. Keep the two or
   three counts the argument actually needs, plus one provenance sentence that names
   the commit and states plainly that the repository is private so a reader cannot
   re-run the numbers. Deleting counts without that sentence leaves the survivors
   looking like unaudited precision.
3. Keep the anchoring story heavy at the open and the close and let the middle be
   purely architectural. Once the system under discussion is on the page it carries
   itself; re-reaching for the metaphor in the middle dilutes both halves.
4. Merge duplicated facts found on the way through. A revision round routinely leaves
   the same claim stated twice in adjacent sentences, and a compression pass is where
   that surfaces.
5. Re-run EVERY gate after compressing. Short-sentence ratio and standalone-paragraph
   counters RISE as total sentences fall, so a file that was green can fail counters
   that were fine before; the comma-cascade flag usually falls. Fix new flags with
   real edits, never by restoring filler.
6. Recompute the SHA-256, re-export, redeploy the review copy, and update the hash in
   the writer note, in the served `source-article-sha256` meta tag, and in the preview
   manifest. A preview still serving the pre-compression hash is a broken handoff even
   though the URL returns 200.

Never cut a claim, a caveat, an attribution, or a limits section to hit a word target.
On this article the reviewer's highest praise went to the section that narrowed the
argument where the author's own evidence ran out, and to a closing that shrank the
claim instead of enlarging it — those are the parts a compression pass must protect.

## Operational references

Use the shared pipeline skill for state reconciliation and deploy scope. The
revision-specific operational recipes are:

- `references/preview-export-and-live-deploy.md` and
  `references/live-deploy-cloudflare-pages.md` for export and live verification.
- `references/preview-vs-live-deploy.md` for separating review copies from live
  content.
- `references/preview-paste-hosted-images.md` when a Medium paste artifact needs
  reachable hosted images. Keep local source assets and hosted paste assets as
  separate artifacts.
- `references/hero-regeneration-and-image-paths.md` and
  `references/hero-image-treatment-2026-08.md` for requested asset replacement.
  Apply the framework's current visual requirements; these recipes do not impose an
  editorial title, overlay, or image-score requirement.
- `references/revision-preflight.md` for package/hash and live-marker mechanics
  where its checks remain applicable. Ignore any superseded editorial rule it may
  quote and follow the framework.

## Preview and transfer boundaries

`preview.html` is generated output, not a source of truth. Rebuild it from the
current article Markdown with the package renderer before serving it. Keep staging,
status, and review notes out of the served article. A local preview proves only the
local render. A public preview proves only the deployed review copy. Inspect the
actual Medium draft before claiming that Medium formatting or image transfer was
verified.

Do not publish, schedule, mutate a Medium draft, or send social copy without explicit
authorization for the exact article and final hash. If a host or deployment becomes
unresponsive, stop cleanup and report the completed proof boundary.

## Compatibility scripts

`scripts/run-all-medium-gates.sh` and other legacy checks remain available for
diagnostics on older packages. They are not the V6 editorial specification and must
not be used to impose fixed word counts, summary blocks, title recipes, rhetorical
exceptions, automatic score targets, or obsolete heading/ending formats. The V6
format verifier plus the semantic prose reviewer are the active review route.
