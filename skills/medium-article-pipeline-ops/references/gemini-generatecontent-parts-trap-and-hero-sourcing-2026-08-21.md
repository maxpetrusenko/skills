# Gemini generateContent parts[] trap + face-free hero sourcing (2026-08-21, government-scam-rules v10)

Worked session: replaced a face-bearing hero (interviewer + CEO + "MODERN | WISDOM" branding) with a
generated face-free/text-free hero when NO image-gen tool key was available (image_generate 401'd,
FAL_KEY absent, mini env empty) — but `~/.hermes/.env` carries GEMINI_API_KEY, the pipeline-sanctioned
generation route.

## Native generateContent — the parts[] trap (hit twice, costs a debug round every time)

```python
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent
Header: x-goog-api-key: <GEMINI_API_KEY>          # keep the key in the header, not the URL
Body:   {"contents":[{"parts":[{"text": prompt}]}],
         "generationConfig":{"imageConfig":{"aspectRatio":"16:9"}}}
```

- **Response layout:** `candidates[0].content.parts[0]` is a short TEXT label ("Here's your ...");
  the IMAGE is `parts[1].inlineData.data` (base64 PNG). Reading `parts[0]` blindly → KeyError
  'inlineData'. ALWAYS iterate all parts and take the one with `inlineData`.
- `generationConfig.imageConfig.aspectRatio: "16:9"` produced a NATIVE 1344x768 image this session.
  NOTE: a sibling session the same day reported `aspectRatio` rejected (400) and
  `responseModalities: ["IMAGE"]` required, output 1024x1024 square. BOTH behaviors are real on the
  same endpoint — try imageConfig.aspectRatio first for 16:9; if a variant 400s, drop it and retry
  (see also article-hero-image-pipeline/references/gemini-generatecontent-direct-fallback.md, which
  documents the square-output variant; the two references disagree on the same-day observations —
  reconcile by trying both).
- Key names in ~/.hermes/.env: GEMINI_API_KEY and GOOGLE_API_KEY both exist (plus BACKUP). Extract
  whichever is present; regex-extract, do NOT `source` the file.
- Prompt hygiene: explicitly forbid people/hands/faces AND text/letters/numbers; name mood, palette,
  lighting. Gemini still occasionally adds text artifacts — vision-verify.

## Search-before-generate chain (all free, no keys)

1. Wikimedia Commons API — MUST add `filetype:bitmap` or you get PDFs:
   `https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=<q>%20filetype:bitmap&srnamespace=6&srlimit=6&format=json`
   then `prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1200` for thumburl + license, 5-6s
   delays between downloads (429 risk).
2. Openverse API: `https://api.openverse.org/v1/images/?q=<q>&page_size=8` -H "User-Agent: hermes/1.0"
   → live.staticflickr.com / upload.wikimedia.org URLs. Keep only by/by-sa/cc0/publicdomain — NC-ND
   is a hard skip (overlay compositing = derivative work).
3. Vision-check EVERY candidate; real-world failure modes: people/hands/faces in nearly all
   "paperwork/bureaucracy" photos, plus readable labels ("DEED OF TRUST", "SECRET", "MODERN | WISDOM"
   branding). Reject on faces, hands, or prominent text/logos. Only after the search chain fails
   cleanly, generate — a generated image is the RELIABLE path for face-free AND text-free.
4. Body-image crop alternative for interview videos: crop a face-free region of a source frame (e.g.
   the data dashboard between the two interviewees, using vision-derived head safety boxes);
   slightly truncated crops are acceptable as deliberate zooms (caption can say "inspect the
   mechanism"). Never reuse a face-bearing frame.

## Overlay composite — bottom-band editorial variant (PIL)

- Base 1344x768; band height ~26%; per-row alpha gradient `alpha = int(168 * (y/band_h) ** 1.2)`
  (dark at bottom, fading up); white letterspaced text, tracking ~0.16 * font size; fonts:
  `/System/Library/Fonts/Supplemental/Arial Bold.ttf` or `/System/Library/Fonts/Helvetica.ttc`;
  thin red accent rule above the text; save JPEG q90.
- Vision-verify final composite: no faces, no stray text besides the overlay, overlay readable,
  exactly one text layer. Also vision-verify the body crop for faces before shipping.
- Export flow: the exporter auto-deletes unreferenced images; `git add -A <slug>/` stages the D
  entries for the old face-bearing frames (verify `git status --porcelain` shows A/M/D).

## Advisory vs blocking gates (don't chase advisory flags)

- BLOCKING: medium-structure-gate.py (run on the mini, next to real assets, via the scp'd script —
  the skill scripts live on the MAIN Mac path, not the mini).
- ADVISORY: anti-slop linter `issues` (stacked_short_sentences, short_standalone_paragraphs) and
  craft-gate lint FLAGS (short-sentence ratio, comma cascades). Reviewer-approved staccato payoff
  lines ("Show the artifact. Name the owner. Define the stop rule.", "Cut spending. Increase
  funding. Fire people. ...") trip these on EVERY run of an otherwise clean article. Verify the
  blocking counts (em_dashes=0, not_but=0, glue=0, stock=0, direct=0) + structure PASS, then stop.
