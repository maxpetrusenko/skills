# Scheduling a fresh (non-package) article — gated draft -> live copy-source -> worker
Verified 2026-08-28 on "Brainwashing Is Real. The Feed Made It Boring". This article had NO
`articles/<slug>/` package (gated in /tmp from a pasted draft). The schedule flow still works
without a package; you just build the copy-source directly from the gated markdown.

## Flow (no package needed)
1. Gate the markdown (anti-slop + structure + image-face; all three must be green).
2. Build a clean-semantic-HTML copy-source from the gated `article-medium.md` into
   `/tmp/<slug>-copy-v1/medium/<slug>/index.html` + `assets/hero.jpg`.
3. Deploy via wrangler from the MAIN Mac (mini's wrangler is unauthenticated):
   `cd ~/Desktop/Projects/maxpetrusenko.com/nextjs && wrangler pages deploy /tmp/<slug>-copy-v1 --project-name maxpetrusenko-nextjs --branch want-mgmt-previews`.
   The project files live under `nextjs/` — deploy the PARENT of the `medium/<slug>` dir.
4. Verify the deployed page AND the hero asset return 200, h2 count>0, no `class="` on
   p/img/body, no forbidden canonical-origin line, read-next + all 3 bio links present.
5. Dispatch the schedule worker to the mini (see SKILL.md Medium Paste Worker Recipe).
   Expect/route around the `HERMES_COMPUTER_USE_AUTO_APPROVE` no-op (see SKILL.md 2b).

## Copy-source builder gotcha — bold-lead -> h2 promotion
Story-first drafts use `**Bold lead.**` paragraph openers for sections. To lift them into h2
section breaks (needed for Medium visual hierarchy, see SKILL.md "story-first drafts need h2s")
match `^\*\*(.+?)\*\*\s*(.+)$` — the trailing period sits INSIDE the bold, so a regex expecting
the period AFTER the closing `**` (`\*\*\.`) matches nothing and the whole article stays one
giant paragraph. Observed h2 count 0 on the deployed page until fixed.
- Correct: `bm = re.match(r"^\*\*(.+?)\*\*\s*(.+)$", s)` -> h2 = `bm.group(1).rstrip(".")`, p = `bm.group(2)`.
- Broken: `re.match(r"^\*\*(.+?)\*\*\.\s*(.+)$", s)` (the `.` must not follow `**`).

## Inline-citation floor after cutting a source
The structure gate needs >=3 inline `[text](url)` links in the body BEFORE Sources (excluding
the read-next line). When a reviewer asks you to cut a paragraph that carried an inline citation
(e.g. Unrestricted Warfare), the citation count drops below 3 and the gate fails on re-run. Fix:
re-anchor one of the remaining sources INLINE at the claim it supports (Brady et al. PNAS 2017 on
moralized-content sharing) rather than only listing it at the bottom. Re-run the gates — the
structure gate's link-count check is authoritative, not the Sources list count.

## URL-verification note (false 403s)
PNAS and Medium article URLs return 403 to `curl` by design (bot-block). A 403 is NOT a dead link.
For academic DOIs use Crossref to verify the paper is real: `https://api.crossref.org/works/<doi>`
returns title/authors/journal/year. For Medium read-next targets use the RSS feed / the known slug.
Do not declare a link broken on a curl 403.
