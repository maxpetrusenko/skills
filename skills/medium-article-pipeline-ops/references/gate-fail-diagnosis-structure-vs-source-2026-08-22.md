# Article gate-fail diagnosis: structure vs source qualification (2026-08-22)

Worked case: `youtube-monster-head-cognitive-biases-hwzjwzni_dc` — "Your Brain Edits Reality
Before You Get a Vote", status `needs_human_resolution`, rating 6 → capped 9.

## The core diagnostic separation

A structure-gate FAIL is the *visible* layer. It often masks a deeper **source-qualification**
blocker, and fixing only the structure dooms the article to a sub-target rating. On Max's
source-of-truth pipeline, separate the two before deciding to fix vs drop:

1. **Structure gate** (mechanical, fast): `medium-structure-gate.py` exit 1. Repairable in minutes.
2. **Source qualification** (the real ceiling): does the package meet the ≥20-diverse-source
   bar (2 X, 2 Reddit, 2 LinkedIn, 4 specialist forums, 5 primary/official, 5 independent
   expert/research, ≥3 that challenge the thesis)? Count the actual `sources/` items and tally
   the inline citations. Wikipedia-only = trust cap, not prose failure.

When the reader says "still short of 9.5 **only because of X sourcing, a trust quality cap rather
than a gate failure**" — that is the authoritative signal that the ceiling is sourcing, not writing.
No amount of rewrite lifts it. The choice is: re-source from scratch, ship the capped rating, or drop.

## Decision ladder (given a sub-target rating with a sourcing cap)

1. Drop it (weakest source in queue; cheapest, honors Max's quality bar).
2. Full re-source (fresh ≥20-source research, then rewrite) — heavy, only if the topic is worth it.
3. Ship the capped rating as-is, but ONLY after fixing the mechanical structure FAILs + re-export.

Pick and state a ranked recommendation; Max picks, never auto-select.

## Structure-gate FAILs seen this case (the mechanical layer)

- `Direct answer` label present (banned) → rewrite as affirmative prose.
- Hero image DUPLICATED (same hero-overlay.jpg on two lines) → gate reports "image REUSED as
  hero AND body". Remove the duplicate line.
- TLDR blockquote above the hero, not under it (move within 12 lines after hero).
- overlay reference by **deployed-absolute URL** (`/medium/<slug>/hero-overlay.jpg`) so the gate
  can't resolve the local `assets/hero-overlay.jpg`. Reference the local relative path instead
  (the file exists next to the article; only the path form is wrong).

## Version drift — live page can be the OPPOSITE of what's on disk

Check its hash triage before trusting either side:

- `version.json` `articleSha256` (the recorded "current" hash)
- `article-medium.md` on disk (the export source) — `shasum -a 256`
- `version.json` `previewDeployed.articleSha256` (what was actually deployed)

In this case: disk `article-medium.md` sha == deployed sha, but the **live page body served an
older anonymized draft** ("Charlie the investor", "Daniel the psychologist") while disk held the
newer NAMED version (Charlie Munger, Daniel Kahneman). Hash equality proved nothing about content.

**Deploy the live page content check, not just hash bytes.** Grep the raw `curl`ed HTML for
content-version markers — the simplest is a name/variant check:

```bash
curl -s -L --max-time 30 "$URL" -o /tmp/live.html
grep -o "Charlie the investor\|Charlie Munger" /tmp/live.html | sort | uniq -c   # stale vs current
grep -c "This page does not exist" /tmp/live.html                               # 404 shell check
grep -o "hero-overlay.jpg" /tmp/live.html | wc -l                               # hero duplication
```

`version.json` `consensusStatus`, `status`, `overview.md` frontmatter (`articleFile`, `rating`)
also go stale independently — in this case overview said `article-v4.md`, rating 9.5 while
version said v12 / rating 6. When state files disagree, the disk export source + rater verdict
are the authority; state files are the trailing record, not the truth.

## Rate-deny pattern

A `source-of-truth` article whose source is a single obscure foreign-language YouTube retread,
supported only by Wikipedia, fails qualification on its face — don't burn a rewrite on it. Flag
it to Max as needs_human_resolution with the ranked recommendation. That IS the output he wants,
preceded by a plain diagnosis of WHY it fails, not a silent rework.
