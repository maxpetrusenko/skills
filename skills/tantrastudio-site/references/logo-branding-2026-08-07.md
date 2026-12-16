# Tantra Studio logo & branding pass (2026-08-07)

Session: Max picked two OpenAI-generated logo candidates, renamed the display brand from
"Presence Atelier" to "Tantra Studio", and wired the chosen icon as favicon + site logo.
This file carries the durable branding facts + the prompt-plan work so future sessions
can iterate without re-doing research.

## Brand review (what Tantra Studio is)

- Product: tantra/somatic massage studio + global practitioner referral network.
  Sessions: nervous system reset (from $222), private tantra, deep repatterning,
  couples (~$400); practitioners $150–300.
- Channels: WhatsApp agent +1 (954) 275 9666 (client booking + practitioner onboarding),
  GBrain for ops knowledge, tantrastudio.app (marketing, CF Pages) + app.tantrastudio.app (agent UI).
- Design language (weblydev-style): Inter, bg #e8e8e5, ink #111110, amber #fec76f,
  dark sections, pill buttons, uppercase kickers, no full-page images.
- Old logo: only a favicon.svg (teal circle #0f3f3f + gold ring #d2a35d + gold dot) —
  old palette, no wordmark, no lockup, no dark variant. Replaced by the new icon.
- Tone north star: grounded, somatic, warm, modern wellness — NOT sleazy, NOT new-age
  kitsch; anonymous-friendly for practitioners.

## Logo tooling research (ranked)

1. `gofastercloud/logoMCP` — local MCP, Apple Silicon (Flux.1-schnell + Qwen3). Brief →
   3 logo concepts 1024x1024, then auto-renders full asset library: mark/horizontal/
   stacked/wordmark variants, light+dark+transparent, PNG 1x+2x, SVG, favicons
   16/32/48/192. ~3 min → 47 assets. Needs 24GB+ RAM (M2 Pro 16GB is tight), HF account
   with FLUX.1-schnell access, ~12GB model download. 0 stars, single-dev — brand-spec
   quality varies.
2. `baoyu-image-gen` (already installed) — fastest path, no new install. google/nano-banana-pro
   (Replicate) or Google/OpenAI image models. `--quality 2k --ar 1:1`, `--ref` for
   iterating on an existing asset. Needs an API key (none in Doppler/env as of 2026-08-07).
3. `SamurAIGPT/ai-logo-studio` — open-source Looka/Brandmark alternative (Next.js SaaS)
   powered by Nano Banana Pro. Good reference architecture; overkill to run for one logo.
4. Skip: logodev-mcp (company-logo lookup, not generation), NetLogo-MCP (not logos).

Recommended flow: nano-banana-pro for concept exploration (fast, high-res) → logoMCP or
hand-crafted SVG for the final asset library (real SVG, proper favicon sizes). AI image
models mangle text → wordmark set with real fonts in SVG/HTML; image-gen only for the mark.

## The 5 prompt concepts (approved direction, reuse/iterate these)

**P1 — Breath mark (icon + lockup)** — abstract breath wave, two arcs meeting at a small
amber dot (third-eye). 1:1 1024 icon + 3:1 lockup (2048x683). Prompt seed: "Minimal luxury
wellness logo icon, abstract breath wave formed by two smooth arcs meeting at a small amber
dot, line art, warm cream #f5f4f0 bg, ink #111110 strokes, amber #fec76f accent, thin
balanced strokes, centered, generous negative space, flat vector, no text".

**P2 — Sacred circle (modernize old favicon)** — keep circle motif, evolve palette:
near-black ring, amber accents, orbit arc. Favicon-first 1:1 1024. Lowest-risk continuity
option. Seed: thin ring + inner orbit arc + solid amber dot on #e8e8e5, flat geometric.

**P3 — Somatic wave / nervous-system line** — single continuous flowing line (regulation
curve) in amber on dark charcoal #111110. Speaks to "nervous system reset". 1:1 icon +
2.35:1 dark strip. Seed: single continuous 2px amber line, ascending-settling wave, dark bg.

**P4 — Monogram "PA"** — geometric sans ligature with amber third-eye dot. For header +
app avatar; works at tiny sizes. 1:1 1024; wordmark handled in SVG with real font.

**P5 — Presence halo / double-circle lockup** — two concentric circles (solid ink outer,
partial amber arc inner) + uppercase "PRESENCE ATELIER" beneath (now "TANTRA STUDIO").
Editorial, matches site kickers. Vertical lockup 1:1.15 + favicon crop.

Max picked the massage-hands icon (not any of the 5 concepts) — the concept prompts remain
useful for future iterations (dark variant, alternate marks, lockups).

## Selected logo assets

| Asset | File | Notes |
|---|---|---|
| Primary (chosen) | `assets/logos/logo-hands-local.png` | 512x512 PNG, flesh-tone hands icon |
| Primary twin | `assets/logos/logo-circles.png` | 512 JPEG, same image (source URL 2) |
| Alternate | `assets/logos/logo-hands.png` | 1043x1042 JPEG, black line-art circle (source URL 1) |
| Site copy | `site/assets/logo.png` | used by header chip + JSON-LD + favicon gen |
| Favicons | `site/assets/favicon-16/32/48.png`, `apple-touch-icon.png` | generated via `sips -z` |

Source URLs (OpenAI static-rsc links, may expire): stored in this session's delegate
context; if regenerating, re-ask Max or re-run from the chat history.

## Rename scope checklist (site)

- Header brand links (all HTML): `Presence<em>Atelier</em>` → `Tantra<em>Studio</em>` with logo chip.
- `<title>` / og:site_name / og:title: drop "— Presence Atelier" suffix.
- inquiry.html WA prefill: "interested in Presence Atelier services" → "…Tantra Studio services".
- llms.txt: entity + summary lines.
- assets/chat.js: brand-name strings only (not "presence" in KB answers).
- JSON-LD: `"logo"` → /assets/logo.png; `"name"` fields.
- rebrand-map.js comments.
- Do NOT touch body-copy "presence" (concept word).
- Local verify: `python3 -m http.server 8099` (nested pages need `.html` suffix), grep
  for remaining exact "Presence Atelier" (must be 0), `node --check assets/chat.js`.
- Deploy: `cd site && wrangler pages deploy . --project-name=tantra-studio --branch=main`
  (NOT --branch=production — that's a preview, custom domain won't update; ~30s edge lag).


<!-- === moved verbatim from SKILL.md, 2026-09-10 size split === -->

## Branding & logos (2026-08-07)

- **Display brand renamed: Presence Atelier → Tantra Studio** (2026-08-07, Max's decision). Domain `tantrastudio.app` unchanged; anonymity posture unchanged (no personal name/photo on public pages). Brain page updated: `manager/brain/shared/projects/tantra-studio.md`. Site titles now "… | Tantra Studio" (no "— Presence Atelier" suffix); `og:site_name` = "Tantra Studio"; llms.txt `entity:` + summary updated; chat.js KB brand strings updated. Body-copy "presence" (concept word) is NOT renamed — only brand occurrences.
- **Primary logo** (Max's pick): flat flesh-tone massage-hands icon — two hands working a central back/spine shape, thick black outlines, white bg. Files: `assets/logos/logo-hands-local.png` (512x512 PNG, the selected asset) and the JPEG twin `assets/logos/logo-circles.png` (512). Copied to site as `site/assets/logo.png`.
- **Alternate logo** (also liked, not on site): black line-art zen icon — two abstract hands facing each other inside a bold circle. File: `assets/logos/logo-hands.png` (1043x1042 JPEG).
- Favicon set wired: `site/assets/favicon-16.png / favicon-32.png / favicon-48.png / favicon-96.png / favicon.ico` (multi-size) + `apple-touch-icon.png` (180). All HTML `<link rel="icon" href="/assets/favicon.svg">` → PNG 32x32 + `<link rel="apple-touch-icon">`; JSON-LD `"logo"` → `https://tantrastudio.app/assets/logo.png`. **Google SERP icon rule (2026-08-14)**: Google ignores SVG favicons and any favicon <48px → shows a default green-yellow circle. Site now declares the full PNG set (16/32/48/96 + ico) on all 71 pages, plus a branded `og-default.png` (1200x630) as `og:image`/`twitter:image` on pages without a specific image. See maxpetrusenko-site `references/favicon-og-serp-audit-2026-08-14.md` (file not present in this library — pre-existing pointer, unchanged by the 2026-09-14 split)` for the full audit + commands.
- Header brand chip: `<a class="brand">` contains `<img class="brand-logo">` (32x32, white rounded chip, thin border, object-fit:contain) + `<span>Tantra<em>Studio</em></span>`; `.brand-logo` CSS lives in assets/site.css.
- **Logo workflow preference (Max)**: before generating ANY image/SVG, review the brand (what we do: WA + GBrain + tantrastudio.app), then produce 5 prompt concepts (angle / dimensions / thinking) for approval. AI image models mangle text — wordmark is set with real fonts in SVG/HTML; image-gen is only for the mark. Tooling researched: `baoyu-image-gen` (nano-banana-pro via Replicate, Google/OpenAI) for concept exploration; `gofastercloud/logoMCP` (local Flux + Qwen3, Apple Silicon) for full asset library incl. SVG + favicon sizes; `SamurAIGPT/ai-logo-studio` (Nano Banana Pro SaaS) as reference. Full brand review, tool ranking, and the 5 prompts: `references/logo-branding-2026-08-07.md`.
- **City-article expansion** ("tantra massage <city>" SEO articles via the referral service — Lisbon, Berlin, London, Amsterdam, Barcelona, Dubai, Koh Phangan done 2026-08-07; Paris, Ibiza, Goa, Tulum, Bangkok, Los Angeles, New York done same day): full workflow, image-verification step, tone rules, delegation pattern, and index/sitemap/llms wiring: `references/marketing-site-lane.md`.
- **Practitioner recruiting page** (`/practitioners.html`, added 2026-08-07): "tantra masters and healers needed" — funnels to the same WhatsApp number (+1 954 275 9666) with a prefilled practitioner message; nav link added to all pages (34 files, scripted replace of the FAQ→CTA block); sitemap + llms.txt entries. Practitioner intent is now handled by the **backend concierge system prompt** (the client-side KB was REMOVED 2026-08-09 when chat.js was rewritten to call `/api/public/chat` — historical pitfall below still explains why the old KB matching was fragile). **PITFALL (historical, 2026-08-07, old hardcoded chat.js)**: KB matching used levenshtein similarity only, so "I'm a tantra master interested in joining" scored too low vs the short trigger and fell through to the generic fallback. Fix then: `bestMatch()` exact-substring trigger matching FIRST + similarity fallback with a higher bar for short inputs (≤5 chars need ≥0.6). No new Meta number was added — practitioner and client share the same WA number; intent separation lives in the concierge prompt + prefilled message + the Coolify app's practitioner invite flow (`/practitioners` UI + invites).
