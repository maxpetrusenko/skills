# Remove SomaticIntakeTool from /spirituality (2026-08-13)

## Request

Max: "for maxpetrusenko page is still see tantra inquiry. can you remove it?"
Screenshot showed the "SESSION INTAKE" two-column card at the top of
`maxpetrusenko.com/spirituality`. That card is the SomaticIntakeTool
component — the private future-fit inquiry form (context/intention/location/
timing → WhatsApp handoff). Max's stance since the tantra.studio pivot
(Aug 2026): tantra inquiries belong on the tantra studio site, NOT the
personal site.

## Change shipped

- Removed from `nextjs/app/spirituality/page.tsx`:
  - `import { SomaticIntakeTool } from "@/components/forms/SomaticIntakeTool";`
  - the `<section className="section ui-fade-up delay-3"><SomaticIntakeTool /></section>`
    block.
- Kept the static "Inquiry" section (WhatsApp/Email cards) below it — that
  stays as the lightweight contact path.
- Commit `4a01b76` on main (cherry-picked from feature-branch commit
  `0450efc`, which sits on top of `39d0b69`), pushed to origin/main,
  deployed, verified live:
  `curl -s https://www.maxpetrusenko.com/spirituality | grep -ciE 'session intake|somatic-intake|somaticintaketool'` → 0.
- Left in repo (unused by the page, harmless): `components/forms/
  SomaticIntakeTool.tsx`, `app/api/somatic-intake/route.ts`,
  `lib/concierge/tooling.ts` somatic-intake tool (concierge still parses it).

## Ship mechanics that bit this time

- The feature branch (`seo-improvements-og-testimonials`) had uncommitted
  WIP in the SAME file (WhatsApp number migration 17865436688 → 19542759666
  in 6 spots incl. DirectAnswer text) plus 30 other modified files AND
  untracked files tracked on main (pricing/, .env.example, lib/pricing.ts).
- `git commit -- nextjs/app/spirituality/page.tsx` after `git add -p`
  committed the FULL working-tree state (6+/11- instead of 0+/5-), dragging
  the WIP in. Fixed with `git reset --soft HEAD~1` + `git reset HEAD -- <path>`
  + redo `add -p` + commit without pathspec.
- Even after `git stash push`, `git checkout main` aborted on untracked
  files tracked on main → shipped from a worktree instead (see SKILL.md
  "Worktree clean-ship").

## PENDING — offer to Max (not shipped)

Live Inquiry buttons on /spirituality still point at the OLD WhatsApp number
(wa.me/17865436688, retired 786 number); approved number is
wa.me/19542759666 (954 agent line). The feature branch carries the
uncommitted fix for all six spots. Next time Max wants the page CTAs on the
approved number, ship that WIP (clean-ship it onto main the same way).

## Notes

- `spirituality/page.tsx` on main also carries post-Aug-11 branding edits
  ("Spirituality - Tantra & Somatic Energy Work" title, "View practice
  site" — no "Presence Atelier") that differ from the feature-branch HEAD
  version; the cherry-pick auto-merged cleanly because the removal hunks
  were far from the branding hunks.
