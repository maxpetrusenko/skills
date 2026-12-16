# Ebook / downloadable-asset lanes (tantrastudio.app)

Assets Max remembers usually existed. Before saying otherwise, search the disk, not the repo.

## The assets as they stand

| Asset | Status | Path |
| --- | --- | --- |
| "A Gentle Introduction to Tantra" | REAL, 15 pages, 12 sections, 128,438 bytes, PDF `/Title` metadata carries the name. Restored to its original public path. | `/downloads/tantra-studio-introduction.pdf`, cover `/assets/ebook-cover.png` (840x1191 PNG, matches the strip's 148/210 aspect), strip stylesheet `/assets/ebook.css` |
| Rope starter guide | Built as a web edition, ungated, printable to PDF by the reader (`window.print()`, print stylesheet). Replaced the email-gated magnet whose endpoint never existed. | `/guide/shibari-starter` |
| Free magnet ebooks | GENERATED (not found — nothing existed to restore): 20-page shibari and 19-page tantra starter guides, written by the agent from Max's OWN site copy and rendered to PDF. Emailed by the magnet capture route. | `/assets/ebooks/shibari-starter-guide.pdf`, `/assets/ebooks/tantra-starter-guide.pdf`; sources + render README kept OUT of the published tree in `ebooks/` at the repo root |
| `reference-ebook.pdf` | **DO NOT PUBLISH.** 252 pages, scanned, no title metadata, text extraction fails with OCR-required — third-party reference material used to write the original, not a Tantra Studio product. | `Documents/Codex/<date>/<task>/make/work/` |

The homepage strip (`.ebook-intro`: cover link, eyebrow "Free PDF guide", h2, description, meta chips, download button with the `download` attribute, note) sits immediately after `<main>`, above the hero. It links the cover and the h2 to `/ebook` and the button to the PDF.

## Where a stripped asset hides (search in this order)

1. **Spotlight, whole disk.** `mdfind -name tantra` / `mdfind -name ebook`, and content search `mdfind "(kMDItemContentType=='com.adobe.pdf') && kMDItemTextContent=='*tantra*'c"`. Spotlight indexes `~/Documents/Codex` work trees that no repo-scoped `find` will reach.
2. **Earlier release/work trees.** `~/Documents/Codex/<date>/<task>/make/work/release/site/` with its `downloads/` and `assets/`, plus `.../make/outputs/`. A previous agent run's release dir is a full copy of an older site lineage, including files git history never carried.
3. **The factory ledger.** `Desktop/Projects/mission-control/tasks/by-project/<project>-<slug>.md` plus `runs/` and `artifacts/factory/` — records that a build was requested and what it produced (the ebook task's request line reads "Original beginner ebook and top homepage download").
4. **Archives.** `Desktop/Projects/backups/tantra-site/*.tar.gz`.
5. **Git history**, last and token-bound (see pitfalls). A file that only ever lived in a release dir is not in history at all.

## Restore recipe (verbatim, never rebuilt)

1. **Prove the bytes.** `shasum -a 256 <found> <restored>` — both hashes must match. Never regenerate a PDF or cover that already shipped; a re-render is a different artifact.
2. **Restore to the ORIGINAL public path** (`/downloads/tantra-studio-introduction.pdf`). Old links, SERP entries and backlinks resolve again; a friendlier new filename destroys exactly the equity you are recovering.
3. **Port the block markup verbatim** from the old release page and link the old page's stylesheet in `<head>` (`/assets/ebook.css?v=<date>-ebook-1`).
4. **CSS scoping trap.** The original `ebook.css` was scoped `.home-page main .ebook-intro`; the current homepage no longer carries `<body class="home-page">` (it went with the block). Re-scope the rules to `.ebook-intro` instead of re-adding a global body class — other CSS may key off that class, and the strip's own names are unique.
5. **Give the asset a page** when Max asks for one (`/ebook`): cover, what is inside, ungated download, FAQ, JSON-LD. The strip links to it. Wire `sitemap.xml`, `llms.txt`, the blog index if it is blog-shaped, and a contextual link from whichever page the asset's own copy points at (the ebook's last page points at `/referral`).
6. **Gates then baseline**, in the ship worktree (rules 3 and 9h), then push and verify the PDF live (`content_type: application/pdf`, byte size equal to source).

## Pitfalls

- **Token-bound every history grep.** `git log -S"ebook"` matches "face**book**" and `isAllowedGoogle**Book**ingUrl`; 13 commits "mentioned" the ebook and one was real. Use a word boundary (`-S"\bebook\b" --pickaxe-regex`) and read the matching line before reporting where a term lives.
- **A pickaxe hit list is not a file list.** Cross-check with `--name-only` per commit.
- **Do not stop at the first artifact that loosely fits.** The shibari guide was the first thing matching "ebook" and it was not what Max meant. Enumerate all candidates and name them back to him.
- **Check what a found PDF actually is** (page count, `/Title` metadata, whether text extracts) before wiring it to a download button. On a sensitive-niche site, publishing someone else's scanned 252-page book is a copyright and reputation landmine.
- **An email-gated download is only a liability when NOTHING DELIVERS IT.** What was wrong was never the gate, it was the promise behind it: the capture route stored the address and sent no mail, so the gate existed and the artifact did not. The shipped shape is BOTH surfaces — the ungated printable web edition (`/guide/shibari-starter`) and a generated PDF emailed from the capture route, which must send on repeat submits too and must never fail the signup when mail fails (rule 18). Use the ungated edition when the artifact is for reach; use the emailed PDF when it is the funnel's first rung, and never promise an artifact that does not exist on disk.
- **A print/PDF SOURCE file must not live under `site/`.** `validate-site.py`'s `chat_presence_check` requires `assets/chat.js` in EVERY `site/**/*.html`, so a generator HTML parked next to its own output reddens the gate and blocks the deploy it was meant to ship. Keep sources plus the render README in `ebooks/` at the repo root and publish only the PDF.
- **WeasyPrint from the site's own CSS is the render path, with one lib-path export.** `export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` before invoking it, or it dies with `cannot load library 'libgobject-2.0-0'` even with Homebrew pango/glib/cairo installed. Source the palette from `site/assets/site.css` tokens so a generated book looks like the site, keep it self-contained (no `<script>`, no external `url()`, folios via `@page`), and check the page count lands inside the target band before wiring the download button — the first render overshot and had to be re-rendered at a tighter body scale.