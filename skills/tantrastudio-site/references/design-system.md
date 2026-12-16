# TantraStudio design system (site + app)

## Palette (single source: `site/assets/dark-article.css`)

```
--dark:#141f1c   deep green (panel bg)
--dark2:#0c1210  near-black green (page bg)
--ink:#f5f2ea    warm cream (text)
--muted:#c8cfc6  sage (secondary text)
--accent:#e7ad58 gold (CTAs, eyebrows, highlights)
--accent-deep:#b76a42  terracotta (hover / deep accent)
--line:rgba(245,242,234,.14)
--sans:"DM Sans", system-ui, sans-serif
--display:"Instrument Serif", Georgia, serif
```

Text on dark: body `#dce2d7`, muted `#aab4aa`. Grain overlay = inline SVG feTurbulence at `opacity .05-.07` with `mix-blend-mode:soft-light`.

## Rules

- **Course and member-facing UI use this DARK palette** (deep green + cream + gold, Instrument Serif headings, DM Sans body). Max explicitly asked for the course UI "in style of tantra-for-women (colors)". Do NOT ship course surfaces in the light admin/dashboard theme.
- Typography: Instrument Serif for display/headings, DM Sans for UI/body. Load both from Google Fonts (`family=DM+Sans:wght@400;500;600;700&family=Instrument+Serif:ital@0;1`).
- Copy: no em dashes, no AI-slop filler; write plain sentences.
- CTA style: gold fill (`--accent`) with near-black text `#1c1510`, radius ~8px; secondary = 1px `--line` border, transparent bg.

## Reference pages

- **Palette / typography / layout language:** `https://tantrastudio.app/sessions/tantra-for-women` (static `site/sessions/*.html` + shared `site/assets/dark-article.css`). Features: fixed full-bleed looping video bg + scrim + grain, fixed header with gold CTA, article hero (gold uppercase eyebrow, huge Instrument Serif h1, lede, button row, micro line), then serif h2 sections.
- **Structure to emulate for course/program pages:** Shibari Study program page — hero with trailer player, About/meta (released date, categories as chips with counts), instructor intro, long description, membership/support tiers, a per-lesson list with thumbnail + duration + description, and a comments section.

## Surface notes

- Marketing pages are static HTML under `site/` (Cloudflare Pages). The app is Next.js (`app/`) served from Coolify at `app.tantrastudio.app`.
- The members course player (`app/members/members-client.tsx`) is a client component using inline styles; it carries the dark palette via local `C`/`DISPLAY`/`SANS` constants and injects the Google Fonts `<link>` + a `<style>` block.
