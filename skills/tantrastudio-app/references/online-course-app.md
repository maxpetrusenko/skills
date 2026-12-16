# Tantra Studio online course (members app)

Operational facts for the paid online course that lives inside the TantraStudio app. Read this before
touching `/members`, the course catalog, lesson videos, or the public course page.

## Shape of the thing

- Live at `https://app.tantrastudio.app`; the member course player is `/members`.
- Product: **10 modules, 57 lessons**, one-time $49 lifetime purchase via Stripe (with promo codes).
- Catalog is the source of truth for module/lesson titles, durations and object keys:
  `lib/course-catalog.json`. Read it, do not hardcode counts or titles.
- Videos live in the Cloudflare R2 bucket `tantra-course-videos` and are served through **presigned
  URLs** (`src/r2.js`). Keep the bucket private — a public R2 bucket exposes every lesson, and posters
  are the only asset that does not need signing.
- **Catalog order is NOT lesson order.** Sorting a module's lessons by their catalog position renders
  "Lesson 10" before "Lesson 2". Sort by the number parsed from the title, falling back to the catalog
  index so unnumbered lessons keep a stable order.
- Enrollment/purchase state is app data (`DATA_FILE`). It lives in the container writable layer unless a
  volume is mounted at `/data`, so an **image recreate can drop every enrollment**. Verify enrollments
  survived after any image swap — see `self-hosted-deploy-ops` pitfall 19.

## Course UI design system

The course surfaces (members player and the public course page) use the `tantra-for-women` dark palette,
NOT the app's default light theme:

- `--dark #141f1c`, `--dark2 #0c1210`, `--ink #f5f2ea`, `--muted #c8cfc6`, `--accent #e7ad58` (gold),
  `--accent-deep #b76a42`.
- Fonts: display `Instrument Serif`, body `DM Sans`.
- The marketing site already carries these tokens in `site/assets/dark-article.css` — read that file and
  reuse its classes instead of inventing a parallel palette.
- Reference IA worth copying when enriching a course page: the Shibari Study program page shape — hero
  plus trailer, an About/meta row, instructor intro, long description, a per-lesson list with thumbnail +
  duration + one-line description, and a multi-channel support block.
- If the page is dark but the app shell is light, set the `html`/`body` background from the component as
  well, or a light strip shows through on overscroll and short viewports.

## Lesson thumbnails

Poster frames are served statically from `public/course-posters/<videoId>.webp` (640x360 webp, under
~40KB each, generated with one ffmpeg frame roughly 20-25% into each video). Posters are not sensitive,
so keep them on a plain static path — routing them through R2 presigning adds cost for no benefit.

## Purchase confirmation email

Confirmations go out via Resend as `Tantra Studio <hello@tantrastudio.app>`. Stripe deliberately sends
no receipt for a $0 (100%-discount) checkout, so the app's own email is the only record the buyer gets.
Two rules: gate the send on the payment status actually being paid, and key idempotency per purchase id
so webhook retries cannot double-send.

## Zero-trace rule

The course app must never reference or be reachable at a `maxpetrusenko.com` host. The brand host is
`app.tantrastudio.app`. This applies to env vars (`APP_URL`, `TANTRA_STUDIO_APP_URL`), the Coolify app
FQDN list, and any copy.

Audit the Coolify env list for **duplicate rows** still holding an old host. A stale duplicate is the
mechanism that silently breaks magic links and Stripe redirects, because whichever row resolves wins:
list with `GET /api/v1/applications/{uuid}/envs`, delete the stale ones with
`DELETE /api/v1/applications/{uuid}/envs/{env_uuid}`, then re-read to confirm zero rows point at the old
host. These rows are preview/local overrides, so cleaning them needs no rebuild.

## Verifying a signed-in course page

`/members` renders its real content only after sign-in, so the static shell proves nothing. Mint a
Supabase magic-link session and drive it in a headless browser — full recipe in
`self-hosted-deploy-ops` → `references/authenticated-page-verification.md`.
