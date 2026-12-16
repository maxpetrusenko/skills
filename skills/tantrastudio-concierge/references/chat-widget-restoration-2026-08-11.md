# Chat Widget Restoration — 2026-08-11

## What happened

The floating chat widget (bottom-right pill, DeepSeek concierge backend) was **restored** to all 45 pages of `tantrastudio.app`. It had been removed in commit `5039e50` earlier the same day.

## What was restored

- **Asset files recreated**: `site/assets/chat.js`, `site/assets/chat.css`
- **HTML references re-added** (45 files): same pattern as original removal
  - `site/*.html` — 12 files
  - `site/blog/*.html` — 22 files
  - `site/sessions/*.html` — 4 files
- **Lines re-added** (per file, in `<head>` before `</head>`):
  ```html
  <link rel="stylesheet" href="/assets/chat.css">
  ```
- **Lines re-added** (per file, in `<body>` before `</body>`):
  ```html
  <script src="/assets/chat.js" defer></script>
  ```
- A Python script (`execute_code`) added both lines to all 45 files in one pass.

## Widget architecture

The restored widget POSTs to the live backend and falls back to a local KB:

- **Endpoint**: `POST https://app.tantrastudio.app/api/public/chat`
  - Payload: `{messages: [{role: "user", content: "..."}], visitorId: "..."}`
  - `visitorId` is generated once per browser and persisted in `localStorage` as `ts-chat-visitor-id`
- **Backend**: DeepSeek concierge (via `src/concierge.js`), CORS allowlist includes `https://tantrastudio.app`
- **Fallback**: If backend fails or returns no `message`, local KB match fires
  - `bestMatch()` exact-substring trigger match first, then levenshtein similarity with thresholds
  - Unrecognized input → WhatsApp handoff
- **WhatsApp handoff**: After ~3 exchanges or booking-intent keywords → `wa.me/19542759666` with prefilled message
- **Typing indicator**: 3-dot bounce animation shown while awaiting backend response
- **No local message history persistence** (not restored from removed session) — fresh on each open

## Mobile-friendly CSS (key technique)

The widget had no mobile CSS before. The new `@media (max-width: 600px)` block:

```css
@media (max-width: 600px) {
  .chat-panel {
    position: fixed;
    bottom: 0; left: 0; right: 0;
    width: 100%;
    height: min(78dvh, 640px);       /* dynamic viewport height, cap at 640px */
    max-height: 78dvh;
    border-radius: 16px 16px 0 0;     /* top corners only */
    padding-bottom: env(safe-area-inset-bottom);  /* iOS home indicator */
    border-bottom: none;
  }
  .chat-input-row input {
    min-height: 46px;                  /* thumb-friendly tap target */
    font-size: 16px;                   /* prevents iOS auto-zoom on focus */
  }
  .chat-send { width: 46px; height: 46px; min-width: 46px; }
  .chat-chip { min-height: 44px; }
}
```

Key insights:
- Use `dvh` (dynamic viewport height) not `vh` — `vh` is frozen at 100% on iOS when the keyboard opens
- `env(safe-area-inset-bottom)` handles the iOS home indicator
- `font-size: 16px` on inputs prevents iOS Safari from zooming the page when the input is focused
- `min-height: 46px` satisfies Apple's Human Interface Guidelines for touch targets

## Git commit

```
5df84b4 feat(site): restore agent-reply chat widget, mobile-friendly
47 files changed, 979 insertions(+)
create mode 100644 site/assets/chat.css
create mode 100644 site/assets/chat.js
```

Push: `main → origin/main`. CI (`Publish Marketing Site`) passed green in ~56s.

## Live verification results

| Check | Expected | Actual |
|-------|----------|--------|
| `curl tantrastudio.app/` grep `assets/chat` | 2 | 2 ✓ |
| `curl tantrastudio.app/assets/chat.js` HTTP | 200 | 200 ✓ |
| `curl tantrastudio.app/assets/chat.css` HTTP | 200 | 200 ✓ |
| Deployed `chat.css` contains `max-width: 600px` | ≥1 | 1 ✓ |
| Deployed `chat.js` contains POST endpoint | ≥1 | 1 ✓ |
| `curl -X POST .../api/public/chat` (Spanish test) | real AI reply | "Hola, gracias por escribirnos…" ✓, `fallback: false` ✓ |

## What was NOT touched

- `app/` backend, `server.js`, `src/`
- `site/assets/logo.png`, favicon files
- `site/assets/site.css`
- `sitemap.xml`, `llms.txt`

## Backward-compat note on `chat.js` content

The recovered `chat.js` from commit `914ffe9` had **no backend POST logic** — it was KB-only (local levenshtein matching, no `fetch` call). The backend POST + typing indicator + visitorId persistence was **added in this session** by replacing the `handleQuestion()` function in-place. The KB array was retained as fallback.

The original commit `914ffe9` title ("concierge chat uses DeepSeek only") refers to the **backend** (`src/concierge.js`), not the client widget — the client widget at that commit still had only local KB logic. The connected widget with `fetch` POST existed briefly in the repo at `5039e50` removal time but no `git` commit contains both the POST client code AND the backend ref — the client POST was apparently added inline during the removal-session and is now in the restored version.
