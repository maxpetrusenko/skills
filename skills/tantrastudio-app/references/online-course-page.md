# Tantra Studio online course landing page

## Where it lives
- Page: `site/sessions/tantra-online-course.html` (static marketing site `tantrastudio.app`).
- Served by the **"Tantra online course"** dropdown item, which already points every page to `/sessions/tantra-online-course`. No nav rewiring needed for this page.
- Image assets: `site/assets/session-imgs/course/`.

## Course source of truth
- Videos: `/Users/maxpetrusenko/Desktop/Tantra/course/modules` (10 modules, 57 `.mp4`).
- Metadata/analysis: `/Users/maxpetrusenko/Desktop/Tantra/course/_edit_analysis/` (manifest.json, cards/, frames).
- **Counts on the page must be 10 modules / 57 video lessons** — never invent "130+" or a fake instructor/student count.

## Real module structure + softened display titles
Keep **Lingam** and **Yoni** (professional tantra terms). Soften the most graphic words for the public page:
- Squirting -> Release Technique
- Oral Sex Techniques -> Intimate Technique
- with Climax / with Ejaculation -> release / connection

Modules (matches files): Welcome & Foundations (10), How to Work with Tantra (6), Tantric Massage for Men — Lingam (12), Tantric Massage for Women — Yoni (11), Sensitive Massage for Men (3), Nuru Massage (10), Female Release Technique (1), Intimate Technique for Women (1), Kama Sutra (1), Practice Playlist (2).

## Pricing / purchase
- **No public pricing** (removed 2026-08-19 per Max). Buy button links to WhatsApp `wa.me` for manual booking; Stripe shop not yet on the static site.
- No author persona, no dollar figures, one clean offer card.

## Real video frames — the workflow
### Pitfall 1: "lesson cards" PNGs are title cards, not footage
`_edit_analysis/cards/*.png` are almost all **black title cards** (logo + lesson name), not video stills. If you want actual footage (a person being massaged, a studio), extract from the `.mp4` with ffmpeg. If a card IS what you want, fine — but don't assume a "card" is footage.

### Pitfall 2: pasted media-player screenshots have player chrome baked in
Max pastes screenshots from a media player; they include the title bar, control bar, and timestamp overlay. **Re-extract the same moment cleanly from the source mp4** so no chrome shows, instead of cropping the screenshot. If Max explicitly wants a screenshot, ask.

### Pitfall 3: demo lessons disrobe during practice
Men/Women/Nuru demonstration lessons expose the client (and often the practitioner in lingerie). Many frames are NOT public-safe. For safe stills use **fully-clothed instructor teaching frames** (the "How to Work with Tantra" business lessons), OR the exact frames Max explicitly selected — he owns the site and course; his explicit choice of a real frame overrides generic public-safety conservatism.

### Extract + crop + optimize
```bash
# probe orientation first (1928x1080 landscape, or 612x1080 portrait)
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "<lesson>.mp4"
# grab a clean still
ffmpeg -v error -ss <sec> -i "<lesson>.mp4" -frames:v 1 -q:v 2 -y /tmp/out.jpg
```
Then crop to 16:9 with PIL: trim a bottom letterbox bar (near-black rows, only if < ~15% of height), center-crop to 16:9, resize to 1600x900, save JPEG quality 82 optimize.

Portrait talking-head frames (612x1080) crop badly to landscape. Either use naturally-landscape frames, or if you must use a portrait one, set the tile ratio to 4:3 (and crop to a head-inclusive window) rather than forcing 16:9.

### Verify aspect ratio by DOM, not by vision review
A vision reviewer repeatedly misreported true 3:2 and 4:3 tiles as "16:9 / panoramic." Trust `getBoundingClientRect()`: ratio `width/height` is authoritative (3:2 = 1.500, 4:3 = 1.333). Use the DOM measurement to settle ratio disputes; use the reviewer only for the **nudity/appropriateness** gate and framing (head cut off, subject cropped).

### Safety gate per frame
Before shipping, `vision_analyze` the exact final crop. Check: clothed instructor? head/face fully in frame? any exposed buttock/glute/hip/intimate area? lingerie? A framing that shows a partially-exposed client is a fail for a generic marketing tile unless Max picked that exact frame.

## Page layout that works
- Hero: H1 = "Learn the art of tantric massage — for men, women, and couples." Trust line "10 modules · 57 video lessons · Lifetime access".
- Members-area stats: 10 modules / 57 videos / lifetime access.
- Curriculum: the 10 real modules with per-module lesson counts.
- **Practices you'll learn** showcase: 3 cards (Lingam, Yoni, Connection & release / Nuru) using real module frames at 16:9.
- Below the 3 cards: a 4-tile gallery of clothed-instructor frames (Professional practice, Working with couples, Couples walkthrough, Questions & answers) at 4:3.
- Buy card -> WhatsApp; no price, no author.

## Gates to run before done
```bash
python3 site-tools/check-jsonld.py site
python3 site-tools/validate-site.py      # an unrelated blog-file sitemap warning is ignorable
python3 site-tools/check-analytics-wiring.py
```
Serve locally (`python3 -m http.server`) + Playwright: assert every course `<img>` loads (`complete && naturalWidth>0`) and no console errors. Deploy (Cloudflare Pages) only when Max says so.
