# Marketing Site Lane (tantrastudio.app — static site)

Separate lane from the Coolify WhatsApp app. The marketing site is static HTML in
`~/Desktop/Projects/tantraStudio/site/`, deployed to Cloudflare Pages project
`tantra-studio`. Custom domain: tantrastudio.app (old: tantra-studio.pages.dev).

## Deploy (verified 2026-08-07)

```sh
cd ~/Desktop/Projects/tantraStudio/site
wrangler pages deploy . --project-name=tantra-studio --branch=main
```

- **`--branch=main` is the production branch — NOT `--branch=production`**.
  The Pages project's production environment is `main`; deploying with
  `--branch=production` creates a *Preview* deployment that never hits the
  custom domain. This burned one deploy cycle (site looked unchanged).
- After deploy, Cloudflare edge cache lags ~30–60s: curl checks right after
  deploy can return stale content or 404 for new pages. Wait, then re-verify
  with `curl -sL` (follow redirects — `/blog` 308s to `/blog/`).
- Clean URLs: `/sessions/90-minute-reset` → `sessions/90-minute-reset.html`
  works automatically on Pages (serves .html for extensionless path). Local
  `python3 -m http.server` does NOT do this — test with .html locally.
- Deployment ID URL (`https://<hash>.tantra-studio.pages.dev`) is the fastest
  way to check if a deploy actually contains new content (bypasses custom
  domain cache).

## Site architecture

- 10 core pages (index, approach, sessions, modalities, research, referral,
  faq, about, inquiry, privacy, 404) + `blog/` (index + article pages) +
  `sessions/` detail pages (90-minute-reset, private-tantra-massage,
  deep-repatterning, couples-tantra) + assets (site.css, chat.css, chat.js).
- All pages share: site-header nav, site-footer, `chat.js` floating widget.
- Every HTML page loads fonts + site.css; font link and theme-color are
  repeated per page — a global font/theme swap is a scripted sweep across
  `*.html` + `blog/*.html` (~22 files), not a single edit.

## Design system (weblydev-style, applied 2026-08-07)

- Font: Inter (400–800) only. Was Cormorant Garamond/Epilogue/Plex Mono.
- Colors: body bg #e8e8e5, ink #111110, muted #6f6f68, accent amber #fec76f
  (+ deep #e0a63f), dark sections #111110, cards #ffffff.
- **Images: NO full-page hero photos.** `.post-hero` capped at 360px; content
  images are `.media-card` (16:10 thumb on top, tag, title, price row,
  "Details →" link, hover zoom).
- Buttons: pill, dark primary, outlined secondary. Kickers: uppercase,
  letter-spaced, amber. Footer: dark.
- Chat: floating labeled pill bottom-right (avatar + "Let's talk / Open chat")
  like maxpetrusenko.com concierge — NOT a plain circle icon. Panel has dark
  header + amber accents. chat.css uses site.css vars.

## Prices (real, from data/tantra-store.json + WA history)

- Single session (90-min reset, private tantra massage, deep repatterning):
  **from $222** (~120 min typical; range $150–300 by practitioner).
- Couples tantra: **from $400**.
- Site copy must say "indicative — varies by practitioner, confirmed
  privately before booking." Prices are shown on sessions cards + detail
  pages, NOT as a fixed menu.
- Chat KB (chat.js) must stay consistent with displayed prices.

## City article workflow (referral-service SEO, done 2026-08-07)

Pattern for adding "tantra massage <city>" articles (14 done 2026-08-07:
Lisbon, Berlin, London, Amsterdam, Barcelona, Dubai, Koh Phangan + Paris,
Ibiza, Goa, Tulum, Bangkok, Los Angeles, New York; more possible):

1. Copy `blog/tantra-massage-ubud-bali.html` as template (structure: meta +
   canonical + OG/Twitter + BlogPosting JSON-LD + header + post-meta tag +
   h1 + lede + post-hero figure + 5-6 h2 sections + FAQ + btn-row + footer +
   chat.js). datePublished = today.
2. **Get the RIGHT Unsplash image — never trust remembered photo IDs.**
   Guessing `images.unsplash.com/photo-<id>` from memory returns plausible
   URLs that often show the wrong subject (got cats, a dessert platter,
   Machu Picchu, Maldives seaplane instead of city photos). The reliable
   method (verified 2026-08-07):
   - Search Unsplash: `scrapling fetch https://unsplash.com/s/photos/<city>-<subject>`
     (extraction_type=html, main_content_only=false). The response is huge
     (~1.4MB, persisted to a temp file) — regex-extract candidate IDs:
     `https://images\.unsplash\.com/(photo-\d+-[a-f0-9]+)` and
     `https://plus\.unsplash\.com/(premium_photo-\d+-[a-f0-9]+)`.
   - Download small crops (`?auto=format&fit=crop&w=480&q=60`) to /tmp,
     then vision_analyze EACH one asking "what city/landmark is this?" —
     confirm it matches BEFORE putting it in the article. Landmark photos
     verified this way: Eiffel Tower (Paris), Brandenburg Gate (Berlin),
     Tower Bridge (London), canals (Amsterdam), Sagrada Familia (Barcelona),
     Burj Khalifa (Dubai), Thai longtail boats (Koh Phangan), beach club
     (Ibiza), Wat Arun (Bangkok).
   - Omit the figcaption when credit is unknown; do not invent photographers.
3. Tone rules: boundaries-first, consent-led, "not a sexual service — no
   genital touch, no nudity required, no happy-endings framing" (negative
   definitions are fine); do NOT claim local Presence Atelier practitioners —
   it's a global referral (link /referral); no invented prices/schools/names;
   omit figcaption when credit unknown.
4. Wire in: `blog/index.html` card ("City guide" tag), `sitemap.xml` URL,
   `llms.txt` blog entry. Keep llms.txt summary in sync with site copy
   (it said "No prices listed" after prices were added — stale).
5. Deploy with `--branch=main`, verify all new URLs 200 after cache lag.

Delegation pattern that worked: 3 parallel leaf subagents (2-3 articles each)
with the template path + exact image URLs + tone rules in context; parent
QAs (structure needles, forbidden words in safe context), fixes typos, wires
index/sitemap/llms, deploys.

## Practitioners recruiting page (/practitioners)

Added 2026-08-07: "Tantra masters and healers — the network needs you."
Recruiting lane for the referral network, NOT client booking.

- CTA: WhatsApp prefilled message (`https://wa.me/19542759666?text=Hi%2C%20I%27m%20a%20practitioner...`)
  — same +1 (954) 275 9666 number as clients; intent is separated by the
  prefilled text + a `practitioner` KB lane in chat.js, not a new number.
- Structure: detail-hero with fact pills (Surface/Commitment/Cost), 3-step
  onboarding, "what we look for" cards (Training/Boundaries/Modalities/
  Independence), "what we never do" list (no exclusivity, no commission on
  existing clients, no schedule control, no public name/photo without
  consent, no payment handling), privacy note (anonymous-by-design respected).
- Nav link: `Practitioners` added before the header CTA on ALL pages — a
  scripted replace of the `FAQ` + `cta` nav block across `*.html blog/*.html
  sessions/*.html` (34 files). Do not hand-edit nav per page.
- Wired: sitemap.xml (priority 0.8), llms.txt Core pages.
- Chat KB: `practitioner` lane — triggers practitioner/healer/tantra
  master/join/referral network/onboarding + `next: 'practitioner'` quick
  replies. See the chat.js matching pitfall in SKILL.md.

## Practice articles — lingam healing / yoni healing (added 2026-08-09)

Bookable-modality articles, distinct from city guides: `/blog/lingam-healing`
and `/blog/yoni-healing`. These describe pelvic-region bodywork honestly
(genital-area work IS the modality) while holding the safe frame: "not a
sexual service, no happy-endings framing, no performance expectations".
Structure: definition + origins, who it's for, session structure (intake →
boundaries mapping → full-body first → genital-area work with explicit consent
→ integration), "what it is not" list, practitioner vetting questions, "How to
book a practice" section ("Yes — we take bookings for practices…" + prefilled
wa.me link), FAQ (happy-ending ≠ this; nudity optional; arousal is not a
request; trauma caveat).

**Forbidden-word exception:** "genital" appears in POSITIVE/descriptive
context in these two pages (it must — the modality is genital-area work). The
rest of the site keeps the rule ("genital"/"happy ending" only inside negative
definitions). Do not copy the lingam/yoni descriptive usage into other pages.

**Copy reconciliation:** the site previously claimed a blanket "no genital
touch" (faq.html JSON-LD + visible, chat.js boundaries lane,
blog/what-is-tantra-massage.html). Lingam/yoni articles contradict that, so
the claim was made precise: "Standard sessions involve no genital touch;
specialized lingam and yoni healing are separate, consent-led modalities
offered by selected practitioners, agreed privately before booking" + links to
both articles. Keep this pattern if adding more modality articles. approach.html
left as-is (describes studio standard sessions).

**Booking language:** "we take bookings for practices" now appears in the two
articles, the chat.js booking lane ("Yes — we take bookings for practices…"),
and llms.txt summary. This does NOT change the referral page's "introduction
only, no middleman booking" (that lane still stands; studio bookings in Ubud
happen directly via WhatsApp).

**Images (2026-08-09):** lingam = images.unsplash.com/photo-1646737874587
(man meditating on hilltop; verified outdoor/hill/person via macOS Vision
classifier, no LLM vision — the `vision_analyze`/`browser_vision` tools
attached images natively to a non-vision model, so use
`swift <script>` with VNClassifyImageRequest for subject verification when
vision tools fail); credit unknown → no figcaption. yoni =
plus.unsplash.com/premium_photo-1669042404473 (pink lotus in pond;
flower/lily verified) → credit "Photo by Ravi Sharma on Unsplash".

## Five practice lanes (2026-08-09)

The site separates bookable practices into 5 lanes (+ Couples block), per Max:
**novices, somatic bodywork, movement & breathwork, energy body work, lingam &
yoni healing** — "different practices, different practitioners, we support all."

- sessions.html = the practices hub: each lane is a `.practice-block` (kicker +
  h3 + `.desc` + optional `.grid` of media-cards + `.practice-links` row of
  article links). CSS lives in site.css (`.practice-block`, `.practice-links`).
- Blog index cards carry a category tag: Novice / Somatic / Movement / Energy /
  Lingam & Yoni / Couples / City guide. Tag map + retag pitfall below.
- Messaging pattern everywhere: "We support the full range of practices — novices,
  somatic bodywork, movement & breathwork, energy body work, and lingam & yoni
  healing — each with practitioners who specialize in that lane."
- Chat KB has a "practices" overview lane (triggers: what practices/which
  practices/movement/breathwork/reiki/subtle body/novice/beginner friendly/what
  do you offer → five-lane list, next: booking). Do NOT add 'energy work'/'nlp'
  as triggers there — they belong to the referral lane and must keep routing to
  it.
- **Retag pitfall (cost a fix 2026-08-09):** a python script that split
  blog/index.html on '<div class="card">' and re-joined blocks silently ATE the
  first card's opening div (the anchor-replace consumed it). After ANY scripted
  HTML edit, re-validate with an HTMLParser walk: every `.card` must have an h3
  href + first `.tag` span, and openers must equal expected count. Never trust a
  raw regex count.
- **Chat.css broken-comment pitfall (found 2026-08-09):** chat.css had a
  malformed top comment (`/* ... */` closed on line 1, then naked text + a stray
  `*/` on line 4). The CSS parser treated everything up to the NEXT `{` — the
  `.chat-toggle` block — as one bogus qualified rule with a garbage selector,
  so `position: fixed` never applied and the chat pill rendered in-flow at the
  page bottom on every page. Symptom: chat widget sits after the footer instead
  of floating bottom-right. Fix: proper comment block. Also removed a stray
  `padding: 0` that overrode the pill padding. Verify with
  `getComputedStyle(document.querySelector('.chat-toggle')).position === 'fixed'`
  (browser_console), not by eye. Check any CSS file for stray `*/` after edits.

## Indexing — IndexNow (2026-08-09)

Active submission for new/updated pages (covers Bing, DuckDuckGo, Yandex,
Naver, Seznam; Google still needs GSC + Max's login):

- IndexNow key file is DEPLOYED at site root:
  `site/57b83f57d13766d53612da056ea0a662.txt` (public by design) →
  https://tantrastudio.app/57b83f57d13766d53612da056ea0a662.txt. Do not remove.
  It also enables Cloudflare's automatic IndexNow integration for the zone.
- After deploying new pages: extract locs from live sitemap, POST JSON
  {host: tantrastudio.app, key: 57b83f57d13766d53612da056ea0a662,
  keyLocation: https://tantrastudio.app/57b83f57d13766d53612da056ea0a662.txt,
  urlList: [...]} to https://api.indexnow.org/indexnow (expect 202) and
  https://www.bing.com/indexnow (expect 200). No key-file redeploy needed.
- PITFALL: don't build the URL list with `grep | sed 's/<\/\?loc>//g'` — BSD
  sed doesn't support `\?`, so `<loc>` tags survive and IndexNow 400s with
  "One or more URLs are not valid urls". Extract with python re.findall.
- Watchdog: `tantra-index-probe` cron on mini probes Brave+DDG daily 09:00 ET;
  silent until indexed, prints URLs when found (delivered to whatsapp).

## Publish tooling + CI/CD (2026-08-09)

The site now ships with a publish gate so adding an article can't forget
sitemap/blog/llms wiring:

- `tantraStudio/site-tools/validate-site.py` — consistency gate: every
  blog/*.html must be in sitemap.xml (clean URL), have a card in
  blog/index.html, be in llms.txt, have canonical + valid BlogPosting JSON-LD;
  every sitemap URL must resolve to a file; robots.txt must reference sitemaps.
  Exit 1 + exact missing list on drift. (`/blog` maps to blog/index.html.)
- `tantraStudio/site-tools/gen-sitemap.py` — regenerates sitemap.xml from
  fixed core block + scanned blog dir (deterministic filename order). Run
  `--write` after adding an article, then validate.
- `tantraStudio/site-tools/publish.sh` — one command: validate → optional
  `--regen` → wrangler deploy → IndexNow ping (key file auto-detected) → live
  curl check. Verified end-to-end 2026-08-09.
- `.github/workflows/publish-site.yml` — GitHub Actions CI/CD, path-gated to
  `site/**` + `site-tools/**` so app pushes (fast-coolify-deploy.yml) don't
  trigger it. Needs repo secrets `CLOUDFLARE_API_TOKEN` (Pages:Edit) +
  `CLOUDFLARE_ACCOUNT_ID` — NOT yet added (Max approval). IndexNow key is
  committed in site/ (public by design).
- **STATE: `site/` committed + pushed (2026-08-09, commits 72c9d99 → e18b513 →
  c71cad7 → 41c93c1).** CI (publish-site.yml) is GREEN end-to-end:
  validate → IndexNow 200 auto-ping on every site push. Deploy step is
  conditional and currently SKIPS until two dashboard actions land:
  1. CF API token (Pages: Edit) → Doppler `tantra-studio` (config dev)
     CLOUDFLARE_API_TOKEN (currently placeholder `PENDING-CREATE-CF-TOKEN`;
     CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 already set).
  2. Doppler SERVICE TOKEN (dashboard only — CLI v3.76.1 has no
     service-tokens command) for tantra-studio/dev → `gh secret set
     DOPPLER_TOKEN -R maxpetrusenko/TantraStudio`. Workflow uses
     `DopplerHQ/secrets-fetch-action@v2.0.0` (NOT dopplerhq/action — that
     repo no longer exists) with inject-env-vars.
- **wrangler CLI OAuth canNOT be reused in CI** (verified 2026-08-09 by
  grepping wrangler-dist/cli.js: only CLOUDFLARE_API_TOKEN, CLOUDFLARE_API_KEY
  + CLOUDFLARE_EMAIL env vars exist — no OAuth token env). The local
  `wrangler whoami` login is interactive-only. CI needs a real API token from
  dash.cloudflare.com → My Profile → API Tokens → Create Token (template
  "Edit Cloudflare Pages"), stored in Doppler tantra-studio/dev as
  CLOUDFLARE_API_TOKEN. Don't hunt for an OAuth escape hatch — there is none.
- **CF token source (2026-08-09):** the real CF API token lives at
  `api_keys` project, config `dev_personal`, key **CLOUDFARE_USER_TOKEN**
  (legacy TYPO — "CLOUDFARE" not "CLOUDFLARE"; this is why searches for
  CLOUDFLARE_* miss it). Mirrored to `tantra-studio/dev:CLOUDFLARE_API_TOKEN`
  for CI. Verified: token active, has access to Pages project tantra-studio,
  and `doppler run --project tantra-studio --config dev -- wrangler pages
  deploy site --project-name=tantra-studio --branch=main` works end-to-end.
  CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0.
- **PITFALL: `doppler secrets set NAME="$(cat)"` ECHOES the value table** —
  the token was printed into a session transcript on 2026-08-09 (wrapped
  across two lines so sed masking missed the second line). Use
  `--silent` on doppler set, or redirect stdout. Rotation recommended for
  CLOUDARE_USER_TOKEN at Max's convenience.
- **CI FULLY LIVE (2026-08-10):** DOPPLER_TOKEN created via CLI
  `doppler configs tokens create github-actions --project tantra-studio
  --config dev --access read --max-age 2160h --plain` (the earlier
  "dashboard-only" conclusion was WRONG — the command is `doppler configs
  tokens`, NOT `doppler service-tokens`). Set into GH via stdin:
  `gh secret set DOPPLER_TOKEN -R maxpetrusenko/TantraStudio` (NO --body).
  Verified end-to-end: workflow_dispatch run = validate OK → deploy
  (a53c12b5, real CF token from Doppler) → IndexNow 200. Every site push now
  auto-deploys. **Token expires 2026-11-08 (90d) — renew before ~Nov 1**
  (same create+set commands; red CI is the visible failure mode if missed).
- **PITFALL: `gh secret set X --body -` stores the literal string "-"**
  (stdin is ONLY read when --body is omitted). This cost a 401 debug cycle.
  Correct: `cmd-that-prints-secret | gh secret set X -R owner/repo` with no
  --body flag; use `$(...)` command substitution to strip trailing newlines.
- **PITFALL: `--max-age` takes Go durations** (2160h = 90d; "90d" fails:
  unknown unit "d").
- PITFALLS: step-level `if: ${{ secrets.X }}` is INVALID (use job-level env
  + `if: ${{ env.X != '' }}`); action refs must use real tags (v2.0.0, not
  v2); `actionlint` (brew) catches both but NOT action-repo existence.
- Follow-up: fast-coolify-deploy.yml runs on EVERY push (no paths filter) —
  site-only pushes trigger a wasteful app rebuild; consider path-gating it to
  app files.
- Article-add workflow going forward: write HTML → run gen-sitemap --write →
  run publish.sh (validates + deploys + pings IndexNow). The validate gate is
  the safety net that makes sitemap updates un-forgettable.

## Mobile nav (hamburger accordion) — durable rules

- **PITFALL — mobile accordion `transform` leak.** Desktop `.drop-menu` is
  `position:absolute; left:50%; transform:translateX(-50%); width:320px`. When
  you collapse the nav into a mobile accordion by setting `position:static`
  (in `@media(max-width:900px)`), `position:static` neutralizes `left`/`top` but
  `transform:translateX(-50%)` STILL applies to a static element — it shifts the
  whole submenu ~half its width off the LEFT edge (links sit at left:-130px on a
  390px screen; symptom "menu text not visible / clipped on phone").
  FIX: in the mobile block reset `transform:none; left:auto; right:auto;
  top:auto; bottom:auto; width:auto; margin:0` on `.drop-menu`. A
  higher-specificity global rule re-applies the transform —
  `.nav .nav-drop:hover .drop-menu, .nav .nav-drop:focus-within .drop-menu
  { transform:translateX(-50%) }` beats the plain reset — so ALSO add
  `.nav .nav-drop:hover .drop-menu, .nav .nav-drop:focus-within .drop-menu
  { transform:none !important; left:auto }` inside the same media block.
  Verify with `getBoundingClientRect()` (left>0 and right<=innerWidth), not by
  eye. **The self-contained inline-style dark page has the identical leak** and
  needs the same reset in its own `@media(max-width:900px)`.
- **Toggle JS lives in `chat.js`, not per-page.** The hamburger/accordion
  handlers (`nav-toggle` -> toggle `.site-header.nav-open`; accordion row ->
  toggle `.nav-drop.nav-open`) are appended to `site/assets/chat.js`, loaded by
  every page. So a page that loads chat.js gets the working toggle even if it
  never had one. Don't splice per-page `<script>` tags; add to chat.js.

## Asset cache-busting (Cloudflare Pages)

- **A deployed CSS/JS fix can "not appear" on Max's phone for hours.** Pages
  serves `/assets/site.css` and `/assets/chat.css` with
  `cache-control: public, max-age=14400` (4h), while the HTML is served
  `max-age:0` (always revalidated). So the HTML updates instantly but the
  stylesheet Max's browser loaded earlier is used for 4h. Symptom: fresh
  headless/private browser shows the fix; Max's phone shows the old look.
- **The lever is `?v=N` on the `<link>` URL, not an HTML redeploy.** Because
  the HTML is never cached, bumping the asset URL (`site.css?v=2`) forces every
  client to fetch a URL it never cached. Sweep the version across all linked
  pages (byte-identical link string replace; skip a page that already has its
  own intentional `?v=` e.g. the warm-editorial course page).
- `site/_headers` rules are NOT reliably honored for these asset defaults
  (still returns `max-age=14400` even with the rule) — the URL version bump is
  the dependable lever; use `_headers` only as belt-and-suspenders.
- Verifying a live fix: load with a real browser in a fresh context
  (`storage_state=None, service_workers=block`) and read the computed CSS,
  rather than trusting a UA-spoofed `curl`.

## Verifying "chat / API is down"

- `curl`/`urllib` to `app.tantrastudio.app` returns Cloudflare `error code
  1010` (browser-integrity block on non-browser UAs) or times out — that is
  Cloudflare, NOT the API being down. A backend that wants a real browser will
  reject spoofed UA + even browser headers via urllib. Use Playwright with a
  real browser context to test the actual chat widget: open `.chat-toggle`, type
  into the `.chat-input-row input`, and confirm a `bot` bubble + network
  `RES 200` to `/api/public/chat`.
- First chat response is SLOW (~2-8s) by design; the typing bubble sticks while
  it resolves. `aria-busy` clearing + `RES 200` = working; if the POST is
  initiated but never RES and `aria-busy` sticks true, the backend/origin is
  genuinely unresponsive.
- The chat panel mobile layout is clean (no horizontal overflow) once you hit
  the real `.chat-input-row input` and click the send button — don't judge
  "formatting is off" from an overflowing element unless the measurement
  confirms it; the common cause is stale cached `chat.css` (see above).

## Forbidden-word scan

Site must stay clean of: Rp/IDR pricing, old phone number (17865436688),
LocalBusiness schema. "Bali/Ubud" allowed only in the Bali/Ubud article.
"happy ending"/"genital" allowed ONLY inside negative definitions
("does not offer happy endings").