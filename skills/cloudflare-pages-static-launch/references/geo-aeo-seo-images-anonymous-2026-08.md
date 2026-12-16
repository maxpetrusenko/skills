# GEO / AEO / SEO pass + real stock images + anonymous-brand privacy (tantrastudio.app, 2026-08-06)

Session-verified recipe for turning a static Pages site into a GEO/AEO/SEO-ready
property: structured-data coverage, 10 blog posts, real (non-AI) stock images,
image sitemap, llms.txt as the AI-agent surface, and the anonymous-brand
privacy regression gate. Companion to `custom-domain-bind-branch-trap-2026-08.md`.

## 1. Structured data (GEO/AEO foundation)

- **FAQPage schema must match the visible FAQs 1:1.** The FAQ page displayed 9
  `<summary>` items but the JSON-LD only had 4 questions — Google/AI agents can
  only cite what's structured. When copy and schema drift, expand `mainEntity`
  to cover every visible Q (same wording), not just a sample.
- **Add Organization + WebSite on every page** as a second JSON-LD block when
  the page only has a page-type schema (WebPage/Service/FAQPage). For
  anonymous/referral posture: Organization with `sameAs`, `contactPoint`
  (telephone, availableLanguage) and NO address; WebSite with
  `potentialAction: SearchAction` targeting the inquiry/intake URL. 404 and
  privacy pages can be skipped.
- **Blog posts**: `BlogPosting` JSON-LD with `author` and `publisher` = the
  Organization (NOT a person) — keeps anonymity and matches how GSC expects
  article markup. Blog index gets `@type: Blog`.
- **AEO copy pattern**: answer-style H2s ("What actually happens in a
  session?"), the target keyword in the first H2 + first paragraph, one short
  FAQ-ish Q&A block at the end. This is what makes the page quotable by answer
  engines, not just rankable by keyword density.
- Validate every JSON-LD block parses after edits:
  `python3 - <<'PY'` extract `<script type="application/ld+json">...</script>`
  blocks and `json.loads` each.

## 2. Real stock images (never AI-generated for a public property)

- Hotlinkable, free, no-API-key sources:
  - Unsplash: `https://images.unsplash.com/photo-<ID>?auto=format&fit=crop&w=1600&q=80`
  - Pexels: `https://images.pexels.com/photos/<ID>/pexels-photo-<ID>.jpeg?auto=compress&cs=tinysrgb&w=1600`
- **Verify EVERY URL before publishing**: `curl -sI <url>` must return
  HTTP 200 and `content-type: image/*`. A verified URL set is the deliverable,
  not a list of search results (Unsplash's own site blocks headless browsers;
  work from known photo IDs and verify via curl).
- Alt text carries the page keyword ("tantra massage in ubud bali — massage
  table with white linen") — that's what AI agents and GSC read.
- Markup: `figure.post-hero > img + figcaption` (credit line) + a small CSS
  block for `.post-hero`, `figure`, `img { max-width:100% }`. og:image and
  twitter:image on every post.
- Themes must match the site's reputation posture: tasteful, generic,
  no nudity, no identifiable faces as focal point.

## 3. Image sitemap + robots

- `sitemap-images.xml` with image namespace:
  ```xml
  <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
          xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
    <url><loc>https://example.com/page</loc>
      <image:image><image:loc>https://images.unsplash.com/...</image:loc><image:title>alt text</image:title></image:image>
    </url>
  </urlset>
  ```
- robots.txt references BOTH sitemaps:
  ```
  Sitemap: https://example.com/sitemap.xml
  Sitemap: https://example.com/sitemap-images.xml
  ```
- AI crawlers (Google-Extended, GPTBot, ClaudeBot, PerplexityBot) are covered
  by `User-agent: * Allow: /` — no per-bot blocks needed.

## 4. llms.txt = the AI-agent surface

- Headers: `site:`, `entity:`, `contact:` (use wa.me link, NOT mailto on an
  anonymous property), `language:`, `topics:`.
- Sections: `## Core pages` (one line per page with keyworded description),
  `## Blog` (one line per post), then `preferred_citation:`.
- Regenerate llms.txt whenever pages are added — it's the file AI crawlers and
  answer engines read first.

## 5. Anonymous-brand privacy regression gate (run before ANY deploy)

Machine-readable files leak identity the most on a brand-anonymous site:

```bash
rg -n "maxpetrusenko|hello@|gmail|@gmail|github.com/<name>" <site>/*.html <site>/*.txt <site>/*.xml
```

Caught this session: `llms.txt` shipped `contact: mailto:hello@maxpetrusenko.com`
on an anonymous site — replaced with the WhatsApp wa.me link. Also verify:
BlogPosting author is the Organization, no `mailto:` anywhere, footer uses the
brand domain (not the old planned domain), no personal name in about/contact.

## 6. Deploy + verify for a content expansion

- `CLOUDFLARE_ACCOUNT_ID=<id>` is REQUIRED for `wrangler pages deploy` when
  the login has multiple CF accounts — without it wrangler lists accounts and
  aborts or deploys to the wrong one.
- Deploy to the project's REAL production branch (`--branch=main`), then verify
  with the Environment column in `wrangler pages deployment list`, and curl the
  LIVE custom domain for each new route + grep title/canonical.
- Check `/blog` (no slash) 308 → `/blog/` 200 is normal Pages directory
  behavior; curl with `-L` or use the slash form for clean checks.

## 7. GSC verification via DNS TXT (token-driven, mostly automatable)

- The `google-site-verification=<token>` TXT can be added to Cloudflare DNS
  via the CF API BEFORE Max logs into Search Console — Google finds it on the
  Verify click. The token itself is generated inside GSC (login-gated), so
  you cannot invent one; but a prior session may already have one (grep
  manager/secrets/session history for `google-site-verification`).
- Once a token exists, publish + verify it end-to-end:
  ```bash
  curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE/dns_records" \
    -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
    -d '{"type":"TXT","name":"<domain>","content":"google-site-verification=<token>","ttl":1}'
  dig +short TXT <domain> @1.1.1.1   # must show the record
  dig +short TXT <domain> @8.8.8.8   # confirm externally resolvable
  ```
- Property creation + sitemap submission remain owner-login steps; prepare a
  helper script that takes the token as `$1` so the flow is one command once
  Max pastes it. Do NOT claim "verified/indexed" unless the GSC API response
  or Max's verify click confirms it.
- **GSC "Couldn't fetch" on a freshly-registered domain is usually a timing
  artifact, not a sitemap bug.** This session: sitemap.xml was valid (200,
  `application/xml`, 21 URLs, correct canonical) yet GSC showed "Couldn't
  fetch" with 0 discovered pages — the property was created before DNS fully
  propagated / the fetch raced domain activation. Fix: verify the sitemap
  yourself first (`curl -sI` content-type + `grep -c '<url>'`), confirm
  canonical + robots reference the live domain, then have Max verify the
  property and resubmit. It self-clears on the next fetch cycle.

## 8. Static-site chat widget → WhatsApp handoff (no trackers)

For an anonymous referral/booking site, a self-contained vanilla JS chat
widget beats any CDN chat provider (no trackers, no third-party dependency):

- `assets/chat.js` + `assets/chat.css`, floating bottom-right bubble,
  `aria-label` on the button (accessibility), styles reuse the site's CSS
  variables (`var(--brass)` etc.) and font stack.
- **Max's flow preference (2026-08-06): the widget should behave like the
  maxpetrusenko.com "Let's Connect" concierge, not a bare Q&A bot.** The
  reference concierge (nextjs/components/concierge/ConciergeWidget.tsx →
  POST /api/consciousness) opens as a full agent panel: agent avatar +
  heading ("Max's agent"), a greeting line, 3-5 quick-ACTION buttons ("I want
  to book a session", "Show me the apps", "I have a tech project question"),
  a free-text input with image/emoji affordances, and a real agent backend
  that understands intent and hands off. A chips-only widget that dumps to
  WhatsApp after 2-4 exchanges reads as a lead form, not a concierge. When
  matching a reference flow, inspect the actual component + its API endpoint
  in the reference repo before building — don't infer from the button label.
- Knowledge base of 8-12 Q&As written FROM the actual page content — read
  faq.html/sessions.html/approach.html/blog posts and derive answers, don't
  invent facts. Quick-reply chips, 2-4 exchanges max, then suggest WhatsApp.
- Handoff: `https://wa.me/<number>?text=<prefilled booking message>` — the
  ONLY conversion path on an anonymous site; never an email/form if the brand
  is referral-only.
- Inject on EVERY page: `<link rel="stylesheet" href="/assets/chat.css">`
  before `</head>` and `<script src="/assets/chat.js" defer></script>` before
  `</body>`. Verify by curling the live page and grepping for `chat.js`,
  `chat.css`, and the wa.me link. Reject any chat solution that adds GA,
  pixels, or third-party trackers.

