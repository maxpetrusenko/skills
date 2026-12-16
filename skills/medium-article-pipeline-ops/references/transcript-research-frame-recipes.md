# Transcript, research-verification, and frame recipes

Field-tested 2026-08-17 on the not-possible package (Chase Hughes, tCxerOrNJn0). All snippets ran successfully.

## 1. VTT → transcript.md with [MM:SS] markers

yt-dlp VTT cue headers end with attributes after the second timestamp (e.g. `align:start position:0%`), so a regex requiring `\n` immediately after the second timestamp matches nothing. Match `[^\n]*` instead, strip `<...>` tags, unescape, and dedupe consecutive identical lines (auto-captions build each phrase progressively, so the same text appears 3-4x):

```python
import re, html
raw = open('transcript.en.vtt', encoding='utf-8').read()
blocks = re.findall(r'(\d{2}):(\d{2}):(\d{2})\.\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}\.\d{3}[^\n]*\n(.*?)(?=\n\n|\Z)', raw, re.S)
lines, prev = [], None
for h, m, s, text in blocks:
    total = int(h)*3600 + int(m)*60 + int(s)
    mm, ss = divmod(total, 60)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    text = ' '.join(text.split())
    if text and text != prev:
        lines.append(f"[{mm:02d}:{ss:02d}] {text}")
        prev = text
open('transcript.md', 'w').write("\n".join(lines))
```

If the default `--sub-lang en` caption request returns HTTP 429 (YouTube rate-limits
the canonical auto-caption track), retry the same video with an alternate caption
track label before declaring the transcript unobtainable: `--sub-lang en-orig` or
`--sub-lang en-US`. Keep the exact-case video ID across every retry.

## 2. Crossref as the paywalled-paper verifier

APA PsycNet, SAGE, Springer, Cell, Science, and TED-adjacent pages 403 curl with "Just a moment...". `https://api.crossref.org/works/<doi>` returns authoritative metadata with no wall:

```bash
curl -s "https://api.crossref.org/works/10.1037/h0046234"   # Schachter & Singer 1962
```

- **Wrong-DOI trap:** a wrong DOI can 404 (Nader 2000: 10.1038/35037052 → "Resource not found"; correct is 10.1038/35021052) OR silently resolve to an unrelated paper (10.1126/science.7403875 → Eimas & Miller infant speech, not LaBerge's lucid dreaming). ALWAYS eyeball the returned title against the claim.
- Title search needs URL-encoding: `https://api.crossref.org/works?query.bibliographic=<urlencoded>&rows=4&select=title,author,container-title,issued` — raw spaces break the query.
- Open-access pages that curl fine when you need more than metadata: PMC (pmc.ncbi.nlm.nih.gov), PLOS, Wikipedia (names + dates + EOG detail for the Hearne-1975 claim), Sleep Foundation, TED talk pages.
- Sources list format that works: `Author (Year). *Title.* Journal. [DOI 10.xxxx/xxxx](https://doi.org/10.xxxx/xxxx)`.

## 3. Talking-head frame pool + sharpness ranking

`select='gt(scene,0.32)'` finds ~1 cut in a 37-min lecture. Extract a time pool and rank instead:

```bash
ffmpeg -i video.mp4 -vf "fps=1/10,scale=1280:-1" -q:v 3 pool/f_%04d.jpg   # 224 frames for 37 min
```

Sharpness without numpy/cv2 (PIL only): convert to grayscale, resize to 320x180, `ImageFilter.FIND_EDGES`, then `ImageStat.Stat(edges).stddev[0]`. Sort descending; take the top ~35 as vision-screening candidates (scp to mini for the claude no-persons/infographic screen). Frame index → time: `(idx-1) * 10` seconds.

## 4. Resume a timed-out scp to the mini

```bash
ssh mini 'mkdir -p /tmp/np-cand'
# after a timeout: list what landed, transfer only the missing
ls cand/ | while read f; do ssh -o ConnectTimeout=10 mini "test -f /tmp/np-cand/$f" 2>/dev/null || echo "$f"; done > missing.txt
scp $(sed 's|^|cand/|' missing.txt | tr '\n' ' ') mini:/tmp/np-cand/
ssh mini 'ls /tmp/np-cand | wc -l'   # verify final count on the mini
```

## 5. Current review boundary

Use the shared V6 framework and its formatting verifier for article structure and
syntax. Use a separate semantic prose reviewer for meaning-level findings. The
legacy craft-gate script may still help diagnose an older package, but its word,
sentence, punctuation, negation, pivot, or block-format counters are not current
acceptance criteria and must not be used to rewrite a V6 article toward a score.
