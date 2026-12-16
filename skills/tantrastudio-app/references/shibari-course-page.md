# Shibari course page (`/sessions/shibari`) — single-product page

Read when: touching `site/sessions/shibari.html`, its price, its CTA/checkout wiring, its
hero imagery, or when adding a *new* fixed-price product page to the marketing site.

## What the page sells (agreed 2026-09-10)

- ONE offer: the online shibari course. One-time **$500**, lifetime access. No subscription
tiers, no free-trial copy, no order-bump/upsell modal, no "limited-time offer" countdown.
(Those existed in the first build and were removed on Max's instruction.)
- Headline volume claim: **500+ video lessons**, 20+ instructors, live classes + community.
- Source product is Shibari Study (`shibaristudy.com`), whose own membership page claims
"800+ Shibari Tutorials", "20+ Instructors", "2M+ completed classes". So 500+ is a
conservative underclaim — safe. Rule: never advertise more than the upstream source claims,
and never invent student numbers, ratings, reviews or guarantees.
- Curriculum copy uses the real category names (getting started, basic knots, frictions,
harnesses: armbinders & strappado / arms-free / gote & takate kote / non-TK chest ties /
futomomo / hip harnesses / leg tie variants / floor play / partial + full suspensions /
predicament play / self-tying / wearable bondage / rope safety / drills & games / rope
bottoming / all about bodies / negotiation / improvisational tying / live replays).
Do not invent module names or per-module lesson counts.

## Price gate (adding a fixed price to any page)

Two exemption lists must both name the page or the publish gate fails:

1. `site-tools/check-card-pricing.py` → `PRODUCT_PRICING_EXEMPT`
2. `tests/browser/pricing-privacy.spec.ts` → `PRODUCT_PRICING_PAGES`

Currently exempt: `/sessions/tantra-online-course`, `/sessions/shibari`, Zarya's 18 localized
package pages, and the private `onboarding/` pages. **Never write a price into a blog post or
a non-product session page** — the gate scans rendered text for `$<n>`/`N USD` and fails CI.
Also banned as CTA wording anywhere: `Book now`, `Get price`, `See price`, `See rates`.

## Checkout truth (why the CTA is WhatsApp)

`POST /api/public/course/checkout` (server.js) reads `config.stripeCoursePriceId`
(`STRIPE_COURSE_PRICE_ID`) and **ignores** the `course`/`plan` fields the page sends. So all
three original plan buttons were charging the Tantra course price. Never point a $500 offer at
that route.
- Today: the buy CTA is a prefilled WhatsApp enrolment message (`wa.me/19542759666`), which is
the studio's normal lane and never charges the wrong amount.
- To switch on card checkout: add a dedicated route/price (`STRIPE_SHIBARI_PRICE_ID`) that the
server honours for `course=shibari`, then point the CTA at it. App deploys are CI-gated, so do
this as its own slice.

## Background video: windows, provenance, and the frame-safety rule

The full-bleed loop is `/assets/videos/shibari.{mp4,webm}` — 60s, 840x480, 30fps, cut from a longer
source and graded dark to match the other practice pages. The grading is reproducible:
`eq=brightness=-0.095:contrast=1.01:saturation=0.88` regenerates the committed file from that source
at correlation ~0.999 (confirm by frame comparison, not by eye).

Current assets (2026-09-10):

| file | length | window of the source |
|---|---|---|
| `shibari.{mp4,webm}` (page background) | 60s | 1:30-2:30 |
| `shibari-practice.{mp4,webm}` (not yet wired to a page) | 130s | 0:20-2:30 |
| `assets/og-shibari-course.jpg` | still, 1200x630 | frame at ~2:00 |

Source of truth: `https://www.youtube.com/watch?v=3HdZFMLsRYc` — 6:07 (366.9s), 840x480, 30fps.
Durable copy at `~/Desktop/Tantra/shibari-source/` (`yt-dlp -f "bv*[height<=1080]+ba/b"`).
Safety map of that source, from dense vision screening: **0:20-2:30 is fully clothed and
theatrical; from ~2:40 onward the performer is in underwear/briefs and the footage is not
public-safe.** The pre-existing 60s loop was cut from 2:50-3:50, so 3 of 6 sampled frames of the
asset THAT WAS LIVE ON THE SITE showed minimal coverage — audit the shipped asset, not just the
source, before assuming a published cut is clean.

- **Preserve the source outside `/private/tmp`.** Upstream clips for a cut are often left only in a
  temp dir, and macOS wipes those on reboot. Copy the source somewhere durable before touching the
  asset, or the only copy is gone by the time the work resumes.
- **A longer cut exposes frames the shorter cut never showed.** Before lengthening a window or moving
  it, extract frames across the ENTIRE proposed range (roughly one every 40-60s) and vision-screen
  each for nudity, partial undress and lingerie. A clip whose published 60s is clean can hold
  minimally-dressed frames immediately outside it — exactly what social platforms flag and what the
  studio's public-safety standard forbids on a marketing page.
- **Report a content block as a decision; never silently pick a substitute.** If the extra runtime
  only exists in frames that fail the screen, render the candidate to a reviewable path (Desktop,
  NOT `site/`) and hand the choice back with the frame evidence. Do not publish it, and do not
  quietly ship the shorter asset while implying the longer one landed.
- **Screen the boundaries at full size, not only a contact sheet.** A 3x3 grid of 480px tiles called
  2:40 "safe"; re-extracting 2:40/2:45/2:50 at 640px showed black briefs. The grid is a cheap first
  pass for locating the unsafe region — always re-check the window's first and last 15s at high
  resolution before encoding, or the cut ships a flagged frame at its tail.
- **Replace the `.webm` and bump the cache-buster with the `.mp4`.** The page lists VP9 webm first,
  so Chrome/Firefox play the webm; copying only the new `.mp4` leaves the old unsafe asset in front
  of most visitors. Both files, then bump `?v=` on the `<source>` tags in `shibari.html`, then confirm
  with `ffprobe` that each file's duration matches the intended window.
- **`blackdetect` settles fade questions.** `ffmpeg -i cut.mp4 -vf blackdetect=d=0.3:pix_th=0.10 -f
  null -` proves whether a dark tail frame is a fade to black (bad for a loop) or just a dim stage
  moment (fine). Run it before re-encoding on a hunch.

## Recurring gotchas found while rebuilding the page

- `chat.js` must be declared AFTER `analytics.js` (the widget fires init-time events; `window.__track`
must exist first). The page shipped them in the wrong order; `check-analytics-wiring.py` now
enforces the order (rule 2c) for every page.
- Hero/OG imagery: `assets/free-flow-shibari.jpg` is a partially-undressed rope close-up —
NSFW-flagged by social platforms and off-policy for a public marketing hero. The hero `<img>` uses
`assets/free-flow-partner-massage.jpg` (clothed hands-on practice), and `og:image` /
`twitter:image` now use `assets/og-shibari-course.jpg` — a clothed, topical rope frame from a
vision-approved second of the source. Do not point the social card at the stock massage photo
again; it reads as a leftover default. Keep vision-verifying any new image.
- Placeholder tokens (`[XX]`, `[00]+`, `[NN]%`, `[Instructor Name]`, `[Course Name]`) must never
ship; they have been live in the JSON-LD `AggregateOffer`, in the hero stats, and on the sibling
`/sessions/shibari-guide` page in six spots including its meta description. Sweep the WHOLE related
cluster, not only the page you are editing — sibling pages built from the same template keep the
same leftovers. Before deploying: `grep -rn '\[[A-Za-z0-9- ]\{1,12\}\]' site/`, an emoji scan
(`[\U0001F300-\U0001FAFF\u2600-\u27BF]`), and an inline-SVG check — emoji on these pages become
`<span class="em" aria-hidden="true"><svg ...></span>`.

## Local CI rehearsal before pushing site work

```bash
cd ~/Desktop/Projects/tantraStudio
python3 site-tools/validate-site.py
python3 site-tools/check-analytics-wiring.py
python3 site-tools/check-jsonld.py site
python3 site-tools/check-card-pricing.py
SITE_DIR="$PWD/site" pnpm exec playwright test --config=playwright.static.config.ts
```

`publish-site.yml` runs all of these on push to `main` touching `site/**`, then deploys to
Cloudflare Pages `tantra-studio` and pings IndexNow. A clean-git-checkout deploy means anything
left uncommitted is silently dropped — commit before/with the deploy.

## Commit hygiene on this repo

The tree usually carries other lanes' uncommitted WIP (e.g. `site/sessions/tantra-online-course.html`,
`site/llms.txt`, `src/**`, `app/**`). Check `git status --short -- <file>` per file and only commit
files whose diff is entirely yours; use the documented branch → `git push origin HEAD:main` route
so a dirty working tree never gets swept into a deploy.
