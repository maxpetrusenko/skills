# TLDR Under-Hero + Ending Order + Mini Ship Quirks (2026-08-21, immune-system v11)

Worked revision that caught a batch of gate/verification issues in one pass. Use as the
checklist when a "passed gate, ready to schedule" article still needs structural fixes.

## Gate ordering — the exact layout the gate enforces (all three tripped in v10)

Canonical head:
```
# <Title>

*<standfirst/subtitle>*

![<alt describing scene>, text overlay <hook>](assets/hero-overlay.jpg)

> <TLDR blockquote 40-60 words — article-specific>

<body...>
```

Canonical ending:
```
<last body paragraph>

For a useful next read, try [<Title>](<live Medium URL from RSS top-10>), another piece about <theme>.

## Sources

- ...

## About the author

<bio>
```

- TLDR must sit UNDER the hero image: the gate looks for the `>` blockquote in the first
  12 lines after the hero line, AND within the first 15 lines of the file. A TLDR above the
  hero fails (observed: immune-system v10 had TLDR at line 4, hero at line 7 → FAIL).
- `## About the author` must come AFTER `## Sources` (v10 had it before → FAIL).
- Read-next must come BEFORE `## Sources`.

## TLDR de-slop rule

A TLDR can pass the structure gate AND the anti-slop lint while still being unusable
template slop. Immune-system v10's TLDR was:
"The practical lesson sits underneath: real systems need clear boundaries, human judgment,
and evidence for every consequential decision. Understanding that mechanism changes how
builders, operators, and readers evaluate the promise before a tool, model, or institution
takes action."
It repeats the title, says nothing about immunity, and uses the "builders, operators, and
readers" / "tool, model, or institution" boilerplate. All linters returned clean (0 issues).
Rewrite rule: the TLDR must name the piece's actual mechanism — e.g. v11's:
"The immune system runs a managed sequence: alarm, messy containment, evidence, precision,
shutdown, and memory. The body spends damage carefully, tolerates collateral in the fast
phase, pays for precision in time, and keeps the archive long after the army stands down."
(41 words, affirmative — no not-X-it-is-Y form.)

## Read-next retarget

v10's read-next pointed at a NON-Medium URL (maxpetrusenko.com/tech/...) and the article
also carried a stale non-canonical "If you like hidden systems..." line. Fix pattern:
- remove/replace non-canonical related lines entirely (don't append a second read-next);
- target ONLY the live RSS top-10 (https://medium.com/feed/@max.petrusenko), theme-matched;
  immune-system → "Scientists Have Confirmed What the Body Already Knew" (a6ee8afb8283).

## version.json stale-state checklist (what the exporter does NOT fix for you)

- `heroImage` may still point at the old source frame (`assets/youtube-frames/selected/01-*.png`)
  while the article references `assets/hero-overlay.jpg` — update heroImage AND add the
  `heroOverlay: {text, method, asset}` block (gate check #3 reads version.json).
- `tags` (Max's stated tags, e.g. "Immunology | Biology | Health") must be mirrored into
  workflow.json `approvedTopics` — both are read by the schedule worker.
- After structural-only edits, keep the last-known rating but record `ratingNote` saying the
  evaluation predates the structural fixes (never claim a fresh rating you don't have).

## Verification check bugs to avoid (false FAILs cost time)

- Exported preview HTML renders `## Sources` / `## About the author` as `<h2>` — grep for
  the rendered `<h2>` positions, NOT literal `## ` markers (literal markers are absent).
- Case matters: `'A Dirty Cut...' in h.lower()` can never match. Lowercase BOTH sides.
- A 16KB static article page is normal; don't gate on a byte-size threshold.

## Mini ship quirks (scp/gh)

- `scp f1 f2 f3 mini:/some/dir/` (multi-file to a trailing-slash dir) can return exit 0
  while NOTHING lands. Single-file scp to an explicit destination filename
  (`scp f1 mini:/abs/path/f1`) works reliably. After any scp batch, verify on the mini
  with `ls -la` + `sha256sum` before trusting state.
- A multi-step `ssh mini 'mv a b && mv c d && ...'` chain that fails mid-way leaves partial
  renames (observed: version.json renamed to version.json.bak-v10 with no replacement
  written). If a batch errors, `ls version.json*` FIRST — restore from the .bak before
  writing new files, or you'll end up with a package that has neither.
- `gh` on the mini is at `/opt/homebrew/bin/gh` (also `~/.local/bin/gh`), NOT
  `/usr/local/bin` — `export PATH=/opt/homebrew/bin:$PATH` before `gh workflow run` /
  `gh run watch` / `gh api`. (Claude is the /usr/local/bin one.)
