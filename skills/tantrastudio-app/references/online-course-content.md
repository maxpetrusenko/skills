# Tantra Studio Online Course — content source of truth

## Real course (not the site's teach-lanes)

When building the tantra online course page or any course content, the source is the REAL course files, NOT the site's generic "teachings" lanes. Inventing generic content ("relaxing/sensory/holistic") or fake counts ("130+", "20+") is wrong — a past mistake.

## Where the course lives

- Course directory: `/Users/maxpetrusenko/Desktop/Tantra/course`
- Modules: `modules/` (source mp4s, 10 module folders)
- Processed/edited copies: `_edited/`
- Per-lesson metadata + src paths: `_edit_analysis/manifest.json`
- Frame thumbnails per lesson: `_edit_analysis/cards/*.png`

## Count (verified 2026-09-06)

- **10 modules, 57 videos** total.
- Count with `find modules -maxdepth 2 -name "*.mp4" | wc -l` (or a shell loop over each module folder).

## Modules in order (name — lesson count)

1. Welcome & Foundations — 10
2. How to Work with Tantra — 6
3. Tantric Massage for Men — Lingam — 12
4. Tantric Massage for Women — Yoni — 11
5. Sensitive Massage for Men — 3
6. Nuru Massage — 10
7. Female Squirting Technique — 1
8. Female Oral Sex Techniques — 1
9. Kama Sutra — 1
10. Practice Playlist — 2  (module folder "10 - Playlist")

Content domain: lingam, yoni, squirting, oral, Kama Sutra, nuru, ethics/boundaries, business/marketing, client intake/loyalty.

## Course imagery — sourcing REAL cover cards (Max: "more images from original content")

When Max asks for images "from the original content / at least one per module", use the REAL per-module cover cards — not stock photos, and not the site's generic teach-lane images.

- Source: `/Users/maxpetrusenko/Desktop/Tantra/course/_edit_analysis/cards/*.png`
- Only the module cover cards: `Module_N_-_*.png` plus `Welcome_-_Start_Here.png` / `Module_10_-_Playlist`. These are branded title frames (Tantra Studio logo + module title stored on the frame) — clean for the public page.
- **Do NOT use lesson-frame cards** (`Lesson_N_-_*.png`): they can show actual practice/explicit content, not safe as-is. If you must use one, vision-verify it first.

## Real video frames extracted from the lessons (Max: "other frames from video / find something ok for public preview")

When Max asks for frames FROM the video (not the branded cover cards), the cover PNGs are not enough. `_edit_analysis/cards/*.png` are ALL title cards (module AND lesson names are burned onto each), and `_edit_analysis/vt*/*.png` are tiny 160x90 thumbs — neither is real footage. Pull a real still directly from the source mp4:

```
ffmpeg -v error -ss <seconds> -i "<module>/Lesson X - *.mp4" -frames:v 1 -q:v 2 /tmp/frame.jpg
```

Two pitfalls that cost the most time:
- **The demo/practice lessons DISROBE.** A "relaxing" or "yoni" practice lesson often exposes the client (bare back, hip, buttock) or the instructor is in lingerie even at timestamps that sound safe. Only the fully-clothed instructor teaching/consultation frames are reliably public-safe — those live in Module 1 (Welcome), Module 2 (How to Work with Tantra), and the FAQ / business / marketing lessons. Probe several timestamps and vision-check every one; a non-explicit-looking back-massage still can still show a partially-draped hip and fail the gate.
- **These teaching frames are shot PORTRAIT (612x1080) or pillarboxed** (vertical content centered in a 1928x1080 canvas). Cropping to 16:9 or 3:2 cuts off the head. Fix: use a **4:3 tile** (`aspect-ratio:4/3`) with a head-inclusive crop `crop=W:H:0:y` (y ≈ 20–60, near the top), then re-crop the source to match. Verify the real rendered ratio via the DOM (`getBoundingClientRect` → width/height ≈ 1.333) — do NOT trust a vision reviewer's verbal ratio claim, which is unreliable; trust geometry you measure, trust the reviewer only for safety (nudity / face cut off).
- **Vision-verify EVERY chosen image** with `vision_analyze` before publishing to confirm it is presentation-safe (a branded title card, a table, a spa setting — no nudity/sexual acts). Even a cover's filename carries the explicit-origin name; the frame content is what matters, check it, not the name.
- Convert to web JPEG and drop the PNG: `sips -s format jpeg -s formatOptions 82 -Z 1200 'Module_N_-_*.png' --out 'Module_N_-_*.jpg'` (source cards are 1928x1080), then `rm *.png` so only the optimized JPGs live in `site/assets/session-imgs/course/`.
- Display at **16:9** (`aspect-ratio:16/9; object-fit:cover`) — the cards are 16:9; the site's default 4/3 crop cuts the logo/title text.
- Wire the "Tantra online course" dropdown menu to `/sessions/tantra-online-course`; a curator-wide check confirms it already points there on all pages (the page is the dropdown's serve target).

## Tone directive (Max, 2026-09-06)

- Keep professional tantra terms **Lingam** and **Yoni**.
- Soften the most graphic words when the page is public/on the non-explicit marketing site:
  - "Female Squirting Technique" → "Female Release Technique"
  - "Female Oral Sex Techniques" → "Intimate Technique for Women"
  - "with Climax" / "with Ejaculation" / "Erotica" → "release" / "connection" / "arousal"
- Frame the course as a **professional practice course "for men, women, and couples"** (use it for yourself, with a partner, or to work professionally).
- Max explicitly said he does NOT see the full explicit names and wants a softer, professional frame — keep it consent-led, non-manipulative.

## Removed by Max (2026-09-06)

- No author/guide persona — no named instructor, no "Your guide" section.
- No pricing model — no dollar figures, no tiers, no "save $43", no "Limited launch pricing", no fake "14-day guarantee / refund 100%".
- Present ONE clean offer card ("what you can buy") with a "Buy the course" button → wa.me.
- Course JSON-LD `offers` carries NO `price` (use `availability: PreOrder` + a description).
- FAQ must NOT assert "Is the course sexual? No" — it IS an intimate practice course; rephrase as "Is this a professional practice course?".