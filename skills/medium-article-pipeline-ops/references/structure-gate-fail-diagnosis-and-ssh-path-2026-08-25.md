# Structure-gate FAIL diagnosis + mini SSH PATH gotcha (2026-08-25, oligarchy v11)

Companion to `structure-gate-herochange-and-gate-override-2026-08-25.md` (same round).
The oligarchy ("Oligarchy Is Worse Than You Think Because It Looks Like Paperwork", v10→v11)
gate-fix surfaced FAIL modes that read as confusing because the check description in the gate
doesn't fully say what trips them.

## The two non-obvious structure-gate FAILs

- **`TLDR blockquote missing UNDER the hero image`** = the `>` blockquote was placed ABOVE the
  hero (title → TLDR → hero). The gate only scans the ~12 lines AFTER the hero image, so a
  blockquote above the hero is invisible to it. Fix: reorder to title → subtitle/deck → hero →
  TLDR blockquote (25-90 words). The deck/subtitle can be an italic line above or below; what
  matters is the `>` TLDR is BELOW the hero.
- **`About the author AFTER Sources`** = (STALE as of 2026-09-04) the gate no longer splits on `## Sources`; it checks `## About the author` against the whole text and sources are inline. Historically the check searched only the slice after `## Sources`, so a no-Sources article failed even with `## About the author` present. Current rule: NO `## Sources` section — sources are inline hyperlinks; read-next before `## About the author`, About-author after the body.

## Read-next dedupe + hero path

- **Two read-next lines**: a `Read next: [Title](medium.com URL)` AND a canonical
  `For a useful next read, try [Title](maxpetrusenko.com URL)`. Keep ONLY the canonical
  `For a useful next read...` line (the `Read next:` medium.com link is a duplicate that 403s to
  curl anyway). Verify the kept URL is live 200.
- **Hero must use the RELATIVE `assets/hero-overlay.jpg`**, not an absolute
  `/medium/<slug>/hero-overlay.jpg`, so the exporter copies it and copy-paste to Medium still
  resolves images.

## Stale-package hash/schema drift (reconcile in one pass)

version.json said `articleFile: article-v10.md` + `articleHash: f6fab8e0...` while
`article-medium.md` was really v9 (sizes differ) and `previewDeployed.articleSha256` /
`workflow.json.articleSha256` were two OTHER hashes. After a structural fix bump version.json
to the new version and: set `articleFile`, set `articleHash`/`articleSha256` to the new file's
hash, set `images.hero` to the overlay asset, ADD the `heroOverlay` block (so the gate's wiring
check actually executes), and sync the `article-medium.md` copy (`cp article-vN.md article-medium.md`).
Re-export with `--allow-low-rating` when the hash changed from the evals — the old rating was for
the pre-fix version. State this honestly: prose unchanged, structure/format only.

## Mini SSH PATH-clobber gotcha (breaks `mv`, `ls`, `sh`)

To place `node`/`npm` on PATH on the mini you must NOT write
`export PATH='/usr/local/bin:\$PATH'` inside a single-quoted ssh command string — the `\$`
becomes a literal `$PATH` token, so PATH collapses to `/usr/local/bin:$PATH` (literal) and every
non-/usr/local/bin command (`mv`, `ls`, `sh`) fails with `command not found`. Use
`export PATH="/usr/local/bin:/usr/bin:/bin:$PATH"` (no backslash-escape game), or write the whole
remote step as a script file and run `ssh <host> 'bash script.sh'`. Observed 2026-08-25 when a `mv`
of a workflow.json temp file failed as `zsh:9: command not found: mv`.
