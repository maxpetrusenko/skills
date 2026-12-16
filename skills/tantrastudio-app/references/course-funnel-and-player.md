# Paid video course: funnel page and members player

Scope: the TantraStudio online course — marketing page on `tantrastudio.app`, members app on
`app.tantrastudio.app`. The CRO rules here generalise to any paid video-course sales page.

## Where things live

- Marketing page: `site/sessions/tantra-online-course.html`, static, deployed by
  `.github/workflows/publish-site.yml` on any push touching `site/**`.
- Members player: `app/members/members-client.tsx` in the `tantraStudio/` repo; push to `main` fires
  `build-push-image.yml` (GHCR image, Coolify pulls it).
- Lesson metadata: `lib/course-catalog.json`. Posters: `assets/course-posters/<videoId>.webp`.
  Videos: R2 bucket `tantra-course-videos` (private, app-signed URLs).
- **Progress is tracked per MODULE** (`recordProgress(moduleId)` writes 100%), never per lesson.

## A video course's sales page must actually show video

Check for a real element, not the affordance: `grep -c '<video' <page>` and look for an `iframe`/embed.
A styled `▶` glyph in a `<div>` is a fake play button, and on the highest-intent page of a video product
that is the entire credibility gap — visitors are asked to pay without seeing one second of the thing.
Self-host the clip the way the session heroes already do (`site/assets/videos/`, poster first,
`preload="none"` so the file only loads on click) rather than hotlinking R2, so the page has no external
dependency and no expiring URL in the markup.

## Verify footage is safe BEFORE it goes on a public page

Never publish course video to a marketing page on trust. Pull a contact sheet and look at it:

```bash
ffmpeg -i lesson.mp4 -vf "select='not(mod(n,600))',scale=320:-1,tile=3x2" -frames:v 1 sheet.png
```

Then load `sheet.png` with `vision_analyze`. Content that is fine behind a paywall may be
reputational poison on a public page for a sensitive brand — check, then state what you saw.

## Free-preview acceptance criteria

A free lesson-1 preview is the strongest proof for a video product, and it is only "working" when all of
these hold. Verify each:

```bash
curl -s -o /dev/null -w "%{http_code} %{size_download} %{content_type}\n" -r 0-1000 <preview-url>
```

- **`206` on a range request** — without byte-range support the player cannot seek, and a non-seekable
  preview is worse than none. `200` here is a defect, not a pass.
- `content-type: video/mp4`, and the poster returns `200`.
- Pick a preview lesson that gives away nothing of commercial value but proves the product is real
  video-first (an intro/welcome, not a technique lesson).
- **Sell at the end of the preview** — end-of-playback is the warmest moment on the page; surface the buy
  CTA there rather than leaving the viewer on a frozen final frame.
- Verify against the LIVE URL, not the deploy run status: Pages workflow status lags well behind the
  edge actually serving the new markup.

## Player engagement triad for long lessons

Lessons here run up to 1h45. Three gaps cost watch time, and all three are cheap:

1. **Resume position.** Save to `localStorage` per lesson every ~5s, restore on `loadedmetadata`,
   clear when finished. Guard the restore (`saved > 3 && saved < duration - 5`) so a stale value cannot
   drop the viewer near the end.
2. **Auto-advance.** Lesson-end used to be a dead end. Offer the next lesson with a short CANCELLABLE
   countdown, and expand the next module in the sidebar so the sidebar agrees with the player.
   Flatten the module/lesson structure to derive "next" — grouping is presentation only.
3. **Playback speed.** A 105-minute lesson needs 1.25x/1.5x. Persist the choice.

Read persisted settings (speed) in a **client-only event handler**, not in a `useState` initialiser:
reading `localStorage` during the initial render makes server and client markup disagree and trips a
hydration warning.

## Pitfall: never wire lesson-end to module-level progress

Finishing one lesson must not call `recordProgress(moduleId)`. Progress is stored per module, so that
marks a whole 12-lesson module 100% complete from a single lesson — progress inflation the customer can
see, and it silently breaks any "modules complete" number. Completion stays a deliberate action via the
module's own button. **Before wiring any completion signal, check the GRANULARITY of the thing it
writes** — a handler named for the lesson writing a module-scoped record is the bug.

## Funnel gaps that repeat on long catalogue pages

- **A long curriculum list dead-ends.** The moment after scrolling 57 lessons is peak intent; put a CTA
  card at the end of the list, not just at the top.
- **Mobile has no persistent CTA** on a long page — add a sticky bar that appears only after the hero
  (so the hero's own CTA still gets its moment).
- **Never repeat the same boilerplate sentence in every row of a generated list.** 57 identical
  "watch this in the members area" lines are noise and an obvious machine tell; make the claim once
  (hero, facts grid, price card) and leave the rows scannable.
- **A promo-code field above the buy button** invites the buyer to leave and hunt for a code; put it
  behind a "Have a code?" toggle.
- Social proof beats every other lever at this price point — but real quotes only, never invented ones.
- Instrument the preview (`preview_play` / `preview_end`) so the conversion claim can be tested instead
  of asserted.

## Price visibility

This page shows the price publicly in the price card, JSON-LD and meta. The standing rule for this brand
is that prices come from the site rather than being volunteered in conversation — so leave the public
price as-is, but flag it for confirmation rather than changing or hiding it silently.
