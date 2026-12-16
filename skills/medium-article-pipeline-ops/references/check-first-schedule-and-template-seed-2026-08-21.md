# Schedule Check-First + Stale Template Metadata (2026-08-21)

Session: china oil crisis article (youtube-china-quietly-saved-world) + time-disappears review fixes.

## CHECK-FIRST rule for scheduling (Max, verbatim)

"articles already scheduled not need. and you should first check that if they are for every
future article."

Before dispatching ANY schedule/paste worker or claiming a slot is free:

1. The oil-crisis article looked unscheduled from every local artifact — version.json said
   `preview_deployed_waiting_max_schedule_approval`, no `mediumDraft.scheduledAt`, absent from
   Medium RSS — yet it was ALREADY on Medium's schedule for **Dec 1, 11:12 AM**. Max supplied a
   screenshot of `medium.com/me/stories?tab=posts-scheduled` as proof.
2. **Absence of local schedule proof is NOT proof of an open slot.** Only the live
   `/me/stories?tab=posts-scheduled` view (read via the mini Chrome computer_use AX lane) or a
   Max-supplied screenshot of it is authoritative. RSS only lists published stories, never
   scheduled ones — RSS absence proves nothing about the schedule.
3. When Max provides proof (screenshot of the scheduled list, or a `medium.com/p/<id>/edit`
   URL), record it into the package's version.json so the workspace agrees with Medium:
   `status: scheduled_YYYY-MM-DD_hhmm`, `mediumDraft: {scheduledAt: "YYYY-MM-DDTHH:MM:00-04:00", proof: "<what Max showed>"}`.
4. Do NOT re-schedule an article that is already scheduled. Do NOT delete/re-paste its draft.

## Stale template-seeded workspace metadata

When a workspace package is created by copying another article's template, `workflow.json` can
inherit the WRONG `sourceUrl` AND `approvedTopics` from the donor article.

Observed: the china oil crisis package's `workflow.json` pointed at the Europe fusion-reactor
video (`https://www.youtube.com/watch?v=bPUAKW1Dyek`) and carried Fusion Energy / Nuclear
Energy / Science / Technology / Future approvedTopics — wrong video AND wrong tags — while
`transcript.md` (correct source) had the real video ID `BkA0bkb6zo0`. The stale
`approvedTopics` also sat in `version.json`.

Before scheduling or tagging any article:
- Cross-check `workflow.json`/`version.json` `sourceUrl` against `transcript.md` / the actual
  YouTube ID.
- Cross-check `approvedTopics` against the article's actual subject. Fix BOTH files (and add
  `tags` to version.json) when they disagree. A stale tag set pushed to Medium publishes the
  wrong topic chips.

## Duplicate ghost overlay (same bug, two articles)

The hero overlay text was rendered TWICE (stacked) on both the oil-crisis article
(`redrawFix` 2026-08-20, "duplicate ghost overlay text removed") and the time-disappears
article (2026-08-21). Signature: PIL text drawn in two passes produces a visible double/ghosted
stack; the fix is a single-pass render (white Arial Bold + black `stroke_width=3`, no ghost).

Detection: vision-check the hero at crop zoom; "duplicated/ghosted/doubled" on the letters'
edges = bad. Pixel-diff confirmation: compare the two candidate files with
`np.abs(old.astype(int)-new.astype(int)) > 30` — a real ghost removal shows tens of thousands
of changed pixels in the text band.

Recovery: the clean single-pass overlay often already exists elsewhere in the package
(`images/hero-overlay.jpg` vs the doubled `assets/hero-overlay.jpg`) — copy the clean one over
the doubled one, re-export, re-deploy, verify the LIVE asset hash changed.

## Reviewer-feedback pattern for "next article" (time-disappears, 9.5/10)

- Remove the TLDR blockquote when a strong narrative hook follows it — reviewer preference:
  keep the subtitle + one short factual setup line, let the reader reach the hook faster.
- Promote the best line to a pull quote (`> The graph is not showing time being destroyed as a
  substance. It is showing a limit of description.`).
- Keep reviewer-approved stylistic beats even when the anti-slop linter flags them: the
  four-beat hook "A cloud of atoms appears. It grows. It shrinks. It vanishes." trips
  `stacked_short_sentences` but the reviewer explicitly praised it ("too good to bury") — an
  intentional beat, not AI slop. Record the reconciliation rather than flattening it.
- Also re-scan the whole article for the banned corrective-negation shapes while applying
  review feedback — the review can pass while hidden `not X, it is Y` constructions remain
  (fixed: "It is not a claim... It is a measurement", "mechanism being tested, not an
  accidental flaw", "This does not mean... It means").

## Mini deploy/export operational notes (confirmed again 2026-08-21)

- `export-medium-public-preview.mjs` defaults `--site-root` to the MAIN Mac path; on the mini
  it fails with EACCES unless you pass `--site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs`.
- node is NOT on the SSH PATH; use `export PATH=/opt/homebrew/bin:$PATH` (mini) before running
  the exporter or node scripts.
- When remote main moved and the worktree has unrelated dirty WIP, `git rebase --autostash
  origin/main` is the clean path (autostash preserves the WIP; verify article files after).
- After a successful deploy workflow, the first curl can race CF edge cache and show the OLD
  content/hash — re-curl after ~30s and confirm the deployment list shows your commit
  (`npx wrangler pages deployment list --project-name maxpetrusenko-nextjs`).
- Vision tool can't open macOS screenshots whose filename contains a Unicode NARROW NO-BREAK
  SPACE (U+202F, macOS puts one before "PM"): copy with a glob (`find -name 'Screenshot*'`)
  to a simple /tmp path before vision_analyze.
