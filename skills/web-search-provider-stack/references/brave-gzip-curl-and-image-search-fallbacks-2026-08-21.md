# Brave curl gzip gotcha + free image-source search fallbacks (2026-08-21)

## Brave Search API — gzip gotcha (cost one call)

Brave returns gzip-compressed bodies. A plain `curl ... | python3 -c 'json.load(sys.stdin)'` fails
with `'utf-8' codec can't decode byte 0x8b` — use `curl --compressed` (or pipe through gunzip):

```bash
KEY=$(python3 ~/.hermes/scripts/brave_key_rotate.py next | tr -d '\n')
curl -s --compressed --max-time 20 \
  "https://api.search.brave.com/res/v1/web/search?q=<urlencoded>&count=6" \
  -H "Accept: application/json" -H "X-Subscription-Token: $KEY" \
  | python3 -c 'import sys,json; [print(r["title"], r["url"]) for r in json.load(sys.stdin)["web"]["results"]]'
```

- Keys rotate via `~/.hermes/scripts/brave-key next` (state in ~/.hermes/state/brave_key_rotation.json).
- Do NOT send `Accept-Encoding: gzip` unless you also `--compressed` — json.load on raw gzip is the trap.
- When the `web_search` tool 403s (Firecrawl backend without key), this Brave path is the fallback that
  works for fact-checking numbers/claims (e.g. verifying a "$15B IRS modernization" figure → found
  dated Forbes/Tax Notes + Treasury-official corroboration in one query).

## Free image-source search fallbacks (hero sourcing, no keys)

1. Wikimedia Commons API — add `filetype:bitmap` to srsearch or you get PDFs:
   `https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=<q>%20filetype:bitmap&srnamespace=6&srlimit=6&format=json`
   then `prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=1200` → thumburl + license; 5-6s delays
   between downloads (429 "robot policy" risk).
2. Openverse API: `https://api.openverse.org/v1/images/?q=<q>&page_size=8` -H "User-Agent: hermes/1.0"
   → live.staticflickr.com / upload.wikimedia.org URLs. Keep only by/by-sa/cc0/publicdomain (NC-ND =
   no derivatives: overlay compositing is a derivative, so skip).
3. Expect failure modes: "paperwork/bureaucracy" photos nearly always have people/hands/faces or
   readable labels ("DEED OF TRUST", "SECRET", "MODERN | WISDOM"). Vision-check EVERY candidate;
   reject on faces, hands, or prominent text/logos. If search fails cleanly, generate instead
   (Gemini REST — see medium-article-pipeline-ops/references/
   gemini-generatecontent-parts-trap-and-hero-sourcing-2026-08-21.md).
