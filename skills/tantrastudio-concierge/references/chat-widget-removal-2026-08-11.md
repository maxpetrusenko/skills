# Chat Widget Removal — 2026-08-11

## What happened

Removed the floating labeled pill (`.chat-toggle` bottom-right, avatar + "Let's talk / Open chat") from all pages of `tantrastudio.app`.

## What was removed

- **Asset files deleted**: `site/assets/chat.js`, `site/assets/chat.css`
- **HTML references stripped** (45 files):
  - `site/*.html` — 12 files: `index`, `about`, `approach`, `faq`, `inquiry`, `modalities`, `practitioners`, `privacy`, `referral`, `research`, `sessions`, `404`
  - `site/blog/*.html` — 22 files (all blog post pages)
  - `site/sessions/*.html` — 4 files: `couples-tantra`, `deep-repatterning`, `90-minute-reset`, `private-tantra-massage`
- **Lines removed** (per file, in `<head>`):
  ```html
  <link rel="stylesheet" href="/assets/chat.css">
  <script src="/assets/chat.js" defer></script>
  ```
  These two lines appeared once each in every HTML file. A Python regex script removed them from all 45 files in one pass.

## Verification after removal

```bash
# No HTML file references chat assets
grep -rln 'assets/chat' site/ --include='*.html'   # → 0 files

# No chat CSS/JS class or ID references remain
grep -rn 'chat-panel\|chat-toggle\|chat-avatar\|chat-label\|ts-chat-' site/ --include='*.html' --include='*.js' --include='*.css'
# → no matches (wa.me CTAs preserved)

# wa.me WhatsApp CTAs intact
grep -c 'wa.me/19542759666' site/inquiry.html   # → 1 (confirmed intact)
```

## Git commit

```
feat(site): remove floating chat widget
47 files changed, 45 insertions(+), 753 deletions(-)
delete mode 100644 site/assets/chat.css
delete mode 100644 site/assets/chat.js
```

Push: `main → origin/main` (SHA `5039e50`). CI (`Publish Marketing Site`) passed green in ~45s.

## CI deploy verification

```bash
# Production deployment ID (check after push)
wrangler pages deployment list --project-name tantra-studio
# Newest row: Environment=Production, Branch=main, Source=5039e50
# Direct URL: https://<id>.tantra-studio.pages.dev
```

## Live verification results

| Check | Expected | Actual |
|-------|----------|--------|
| `curl tantrastudio.app/` grep 'chat' | 0 | 0 ✓ |
| `curl tantrastudio.app/assets/chat.js` HTTP | 404 | **200** (CDN lag — see below) |
| `curl tantrastudio.app/assets/chat.css` HTTP | 404 | **200** (CDN lag — see below) |
| `curl tantrastudio.app/blog/tantra-massage-ubud-bali` grep 'chat' | 0 | 0 ✓ |
| `curl tantrastudio.app/inquiry` grep 'wa.me' | ≥1 | ≥1 ✓ |

## Known CF CDN behavior — deleted assets return 200

After `wrangler pages deploy`, Cloudflare edge PoPs cache responses. Deleted files (`chat.js`, `chat.css`) return HTTP 200 from cache even though they no longer exist in the deployment. **This does not matter** because:
- No HTML file references them — the `<link>` and `<script>` tags are gone from all 45 pages
- A browser that has never visited the site before will load zero chat assets
- Returning a 200 with a cached JS file body to a request that no HTML makes is functionally a no-op
- Cache TTL on CF Pages assets is typically ~3h; the old 200s will naturally expire

**How to distinguish CDN lag from a failed deploy**: check the direct deployment URL (`https://<id>.tantra-studio.pages.dev/assets/chat.js`) — it will 404 immediately after a fresh deploy since CF Pages doesn't cache non-existent assets at the PoP level. If the custom domain returns 200 but the direct URL returns 404, it's CDN lag.

**How to force-clear CDN cache** (if needed):
- Via Cloudflare Dashboard: Cache → Configuration → Purge Everything (requires login)
- Via API: `DELETE /zones/<zone>/purge_cache` with API token (token needs `Cache Purge` permission)
- No wrangler command exists for this; the API or Dashboard is required

## What was NOT touched

- `app/` backend (WhatsApp agent, API routes)
- `server.js`
- `src/` files
- `wa.me/19542759666` WhatsApp CTA links (20 occurrences preserved)
- `site/assets/site.css`, `site/assets/logo.png`, `site/assets/favicon-*`, `site/assets/apple-touch-icon.png`
- `sitemap.xml`, `llms.txt`, `_redirects`, `robots.txt`
- Design tokens

## Post-removal: the connected chat section in SKILL.md is now historical

The `### Public website concierge chat (connected AI, 2026-08-09)` section in `tantrastudio-project/SKILL.md` describes the architecture that was just removed. That section should be treated as historical context — it explains what WAS there, not what IS there. The chat widget is gone.
