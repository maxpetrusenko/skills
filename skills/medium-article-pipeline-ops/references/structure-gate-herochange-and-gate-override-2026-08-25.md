# Structure gate gotchas + mini disk-full cleanup (2026-08-25, monster-head v16)

Two structure-gate gotchas and a confirmed disk-full cleanup set, all hit in the
monster-head ("Your Brain Edits Reality Before You Get a Vote") final-pass revision.

## 1. Hero-wiring check SILENTLY SKIPS when version.json declares `heroChange` instead of `heroOverlay`

`medium-structure-gate.py` reads `vj.get("heroOverlay")` for the wiring / position /
asset-existence checks. A package that records its hero under `heroChange`
(`{"source": "...", "overlay": "..."}`, e.g. after an image-only/hero-swap run) has
NO top-level `heroOverlay` key, so `hero_overlay` is `None` and those checks never run —
the gate can print PASS on a hero that is NOT wired to the composited overlay file.

This is a real gap, not a theoretical one: monster-head v15/v16 carry `heroChange`
(no `heroOverlay`), so the structure gate did NOT validate hero wiring for them. The
working hero in those versions was correct, but only because it was verified manually.

Resolution (do this whenever version.json shows `heroChange` and no `heroOverlay`):
- Check WHICH key the package uses before trusting the gate on hero wiring.
- Verify manually: `grep -o 'assets/hero-overlay[^" ]*' <slug>/index.html` confirms the
  hero `<img src>` points at the composited overlay file, and confirm that file exists in
  the export assets dir (`find <site-root>/public/medium/<slug>/assets -type f`).
- Long-term fix is for version.json to also declare `heroOverlay: {text, method, asset,
  position: "center"}` so the gate actually covers wiring. Do not assume the gate did it.

## 2. Short `>` blockquote (the user-scored deck) can be a legitimate single-check gate override

The gate's TLDR check wants `> ` blockquote of 40-60 words (25-90 tolerated) under the
hero. When the article's ONLY `>` blockquote is a short punchy subtitle/deck (16-17
words) that the human reviewer scored 9.8 and did NOT flag, do NOT bloat it to hit the
band — that would wreck the deck the author approved. Treat it as a documented single-check
override (mirrors the 2026-08-21 gate-override rule: only ONE gate check may be overridden
per round):
- Keep the deck verbatim.
- Record `updateModeNote` in version.json: "Single structure-gate check overridden this round:
  TLDR word count (N) — the deck/subtitle blockquote the reviewer rated X.X and did not flag;
  not changed. All other structure checks pass."
- Report the gate honestly: never claim a PASS on a file that fails one check; state the one
  failing check explicitly in the worker/report.

For monster-head v16 the gate failed ONLY on TLDR word count (17); hero wiring, read-next,
About-author, inline citations, frames-not-stock, real lists, and zero banned patterns all
passed. That single-check override is documented in version.json.updateModeNote.

## 3. Confirmed safe disk-full cleanup on the mini (blocks a small file write)

The mini hit 100% disk during the v16 upload: a 15 KB `.md` write failed with
`no space left on device` even though `df -h /System/Volumes/Data` still showed ~100 Mi
avail — APFS can report avail yet fail a create in the target volume. Treat a
`no space left on device` on ANY mini write as "disk full; clean /tmp first" even when
`df` shows some avail.

Confirmed safe to delete (all transient /tmp, mtime days old, never user data):
- Stale `hermes-*-loop` build dirs — the biggest wins: `/tmp/hermes-contabo-loop` (~1.0G)
  and `/tmp/hermes-prod-loop-ai-math-tutor` (~315M).
- `/tmp/node-compile-cache`.
- Leftover media / frame temps: `/tmp/china_vid.mp4`, `/tmp/laundry-720.mp4`,
  `/tmp/laundry-src.mp4`, `/tmp/hdpool`, `/tmp/china_pool`, `/tmp/laundry-pool`,
  `/tmp/lp2`, `/tmp/hero-overlay-new.jpg`.

Net: cleaned ~1.5 GB and unblocked the write. Always `du -sh /tmp/* | sort -rh | head`
first and only delete old (mtime days back) transient build/media dirs. NEVER delete
`~/.hermes/state.db`, the WhatsApp backup, or Google Drive cloud files without Max's approval.
