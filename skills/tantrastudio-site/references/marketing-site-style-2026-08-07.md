# Marketing site — weblydev-style design + floating chat (2026-08-07)

Session: Max asked to restyle tantrastudio.app like weblydev.com (fonts/style, no full-page
images, floating chat like maxpetrusenko.com) and push right away. This is the durable
design + deploy knowledge from that pass.

## Design tokens (weblydev.com, measured live)

- Font: **Inter** everywhere (body + headings). Google Fonts link used on all pages:
  `https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap`
- Body bg: light gray `#e8e8e5`; ink: near-black `#111110`; muted: `#6f6f68`
- Accent: amber `#fec76f` (deep `#e0a63f`); dark sections/footer: `#111110` with `#f5f4f0` text
- Cards: white `#ffffff` on light sections, `#1f1f1c` on dark sections
- Buttons: pill (999px radius), primary = dark bg + cream text, hover = amber
- Kickers/eyebrows: uppercase, 0.16em letter-spacing, amber color
- Headings: Inter 800, tight letter-spacing (-0.02/-0.03em)
- Borders: `rgba(17,17,16,0.12)` light, `rgba(255,255,255,0.14)` on dark

## Image rule (explicit user requirement)

Max: "not full size images like we have now that takes whole page (embedded in small divs
like on weblydev)". So `.post-hero` figures are constrained media cards:
`max-width: 520px; margin: 32px auto 44px;` image `border-radius: var(--radius)`, border,
subtle shadow, caption centered below. Same for `.post figure` in blog posts. Do NOT make
hero images full-bleed/edge-to-edge on this site.

## Round 2 (same day): clickable media cards + session detail pages + prices

Max's follow-up: "reduce images ... to smth like [weblydev portfolio cards], and maybe
clickable that leads to another page with explanations, diff people have diff prices too."
So the big hero `.post-hero` was REMOVED from home + sessions; the offerings became
weblydev-style portfolio cards. This is now the preferred pattern for listing offerings:

```html
<a class="card media-card" href="/sessions/90-minute-reset">
  <div class="thumb"><img src="...?w=640&q=70" alt="..." loading="lazy" width="640" height="400"></div>
  <div class="media-body">
    <span class="tag">Somatics · First visit</span>
    <h3>Nervous system reset</h3>
    <p>...</p>
    <div class="price-row">
      <span class="price">from $222<small>90 minutes</small></span>
      <span class="card-link">Details →</span>
    </div>
  </div>
</a>
```

- `.media-card`: `padding: 0; overflow: hidden; flex column`; `.thumb` aspect-ratio 16/10,
  img `object-fit: cover`, hover scale(1.05) zoom; `.price-row` flex space-between with
  price (700 weight) + small duration label under it; `.card-link` amber "Details →".
- Full card is an `<a>`, so the whole card is clickable (weblydev pattern).
- Detail pages live at `site/sessions/{90-minute-reset,private-tantra-massage,
  deep-repatterning,couples-tantra}.html` (clean URL `/sessions/90-minute-reset`).
  Structure: `.detail-hero` (eyebrow + h1 + lede) → `.detail-facts` pills
  (`.detail-fact` + `.detail-fact.price-fact` dark pill) → small `.post-hero` image →
  `.prose.detail-body` sections ("What this session is / Who it's for / What happens /
  Price") → `.detail-cta` WhatsApp button + "All sessions" secondary + by-request note.
- Prices: from `data/tantra-store.json` — single ~$222, couples ~$400, practitioners
  $150–300 range. Copy formula: "from $X", "Prices are indicative and vary by
  practitioner — confirmed privately before booking." Keep the chat KB in sync
  (chat.js used to answer "no prices listed publicly" — wrong once prices were shown).
- Remember to add new pages to `sitemap.xml`.

## CF Pages behaviors learned in round 2

- Clean URLs: `/sessions/90-minute-reset` serves `sessions/90-minute-reset.html`
  automatically on CF Pages. Python http.server does NOT (404 on clean URL; needs `.html`).
- Edge cache lag: after deploy, custom domain can 404/stale for ~30s while
  `https://<deployment-id>.tantra-studio.pages.dev` is already fresh. Verify against the
  direct deployment URL or re-curl after a short sleep; don't panic-deploy twice.
- Reading Max's macOS screenshots: Finder filenames contain U+202F narrow no-break spaces
  (`Screenshot 2026-08-07 at 12.04.53 PM.png`), which break literal `cp`/vision paths.
  Copy via glob: `python3 -c "import glob,shutil; shutil.copy(glob.glob('Screenshot*12.04.53*')[0], '/tmp/shot.png')"`.

## Chat widget (maxpetrusenko.com concierge style)

Max: "remove chat from bottom and make it floating like on maxpetrusenko.com". The old
widget was ALREADY fixed bottom-right (plain circle) — what he wanted was the labeled
pill. Concierge recipe (measured from maxpetrusenko.com):

- Shell: `position: fixed; bottom: 22px; right: 24px; z-index: 900; display: flex;`
- Pill: row layout, `gap: 12px`, padding `10px 20px 10px 10px`, `border-radius: 999px`,
  `align-items: center`, box-shadow `0 18px 45px`, hover = lift + scale
- Avatar: 44x44 round `object-fit: cover` image (we used the site's meditation Unsplash
  photo cropped `w=96&h=96`)
- Label column: title 15px/600 ("Let's talk") + sub 12px/400 opacity .82 ("Open chat"),
  cream text `#fff9f1`
- Panel: white card, dark header (`--dark` bg, amber uppercase sub), user bubbles dark,
  bot bubbles `--bg-2`, chips pill style, WA CTA green `#25D366`
- Implementation: `assets/chat.js` injects pill markup into `.chat-toggle`; `assets/chat.css`
  styles it. KB/panel logic in chat.js unchanged.

## Deploy flow (CF Pages, project tantra-studio)

```sh
cd ~/Desktop/Projects/tantraStudio/site
python3 -m http.server 8099   # preview, screenshot-verify
wrangler pages deploy . --project-name=tantra-studio --branch=main   # PROD = main!
curl -s https://tantrastudio.app/assets/site.css | head -3            # verify live
```

- `--branch=production` → PREVIEW env, custom domain unchanged (silent no-op risk).
- Site is static, deployed via wrangler, NOT via git push to the repo (pushing main would
  trigger an unrelated Coolify rebuild of the Docker app).
- Font/theme sweep across all HTML: regex `Cormorant\+Garamond...Epilogue...IBM\+Plex\+Mono`
  → Inter link + `theme-color #f7f2e6` → `#e8e8e5`, 22 files, verify no leftovers.
