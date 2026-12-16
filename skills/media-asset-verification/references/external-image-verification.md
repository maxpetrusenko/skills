# External image verification (dead thumbnails, rotted CDN URLs)

Why this exists: an external image URL can 404 while the HTML, the diff, and every local link checker stay
green. The file is correct and the picture is gone. No amount of reading the change catches it; only a
fetch does.

## 1. Collect every external image URL

Scan the deployable tree for all three shapes, because a page can carry the same asset in a card, in its
share metadata, and in structured data, and only one of them may be stale:

- `<img ... src="http(s)://...">` — any attribute order, single or double quotes
- `<meta property="og:image" ...>` and `twitter:image` — the `content` attribute may come BEFORE the
  `property`/`name` attribute, so match both orders
- `"image": "http(s)://..."` inside JSON-LD

Also confirm same-origin `src` files exist on disk: local link checkers usually resolve `href`, not `src`.

## 2. Probe them, tolerating normal CDN behaviour

- Send a GET with a UA and `Range: bytes=0-2047`.
- **HTTP 206 is a live image.** CDNs (Unsplash among them) answer a Range request with 206 Partial Content.
  Treating 206 as anomalous makes the whole run noisy and trains the next reader to ignore the gate.
- Fail only on 404 / 410. Retry once, then report every other non-200 (403, 429, 5xx, timeout, DNS) as a
  warning, so a flaky host cannot block a deploy.
- A 200 with a zero-byte body is still a broken image.

```python
import concurrent.futures as futures, urllib.request, urllib.error

def probe(url, timeout=8, attempts=2):
    last = ""
    for _ in range(attempts):
        try:
            req = urllib.request.Request(url, method="GET", headers={
                "User-Agent": "image-check/1.0", "Range": "bytes=0-2047"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.getcode() in (200, 206):
                    body = r.read(2048)
                    return (url, "ok", body and "has-bytes" or "zero-byte body")
                last = str(r.getcode())
        except urllib.error.HTTPError as e:
            last = str(e.code)
            if e.code in (404, 410):
                return (url, "dead", last)
        except Exception as e:  # transport failure = warn, never a silent pass
            last = type(e).__name__
    return (url, "dead" if last in ("404", "410") else "warn", last)

with futures.ThreadPoolExecutor(max_workers=12) as pool:
    results = list(pool.map(probe, urls))
```

## 3. Prove it in a real browser, not just with curl

```js
[...document.images].filter(i => i.complete && i.naturalWidth === 0)
```

- `naturalWidth === 0` on a `complete` image is the definition of a broken render.
- Lazy images below the fold report `complete === false`. That is not a pass. Force them, wait, rescan:

```js
// force eager, then re-scan in a second call after a few seconds
(() => { document.querySelectorAll("img[loading=lazy]").forEach(i => {
  i.loading = "eager"; const s = i.src; i.src = ""; i.src = s; }); })()
```

A page reporting 40 "pending" images has proved nothing. `70 of 70 decoded, 0 broken` is proof.

## 4. Wire a gate so the next one is caught

Put the probe in CI beside the link check. Only the 404/410 case fails; everything else warns. The Tantra
site carries a wired-in implementation at `site-tools/check-external-images.py`, with
`site-tools/external-image-allowlist.txt` for URLs that are dead on purpose. Prove the gate can actually
fail before trusting it: point it at a scratch directory containing the known-dead URL and assert exit 1.

## Pitfalls

- `re.findall` on a pattern with ONE capture group returns plain strings, so indexing a match (`m[1]`)
  yields the second CHARACTER of the URL — a probe list full of `'t'`. Validate that every capture starts
  with `http`, and fail the check loudly when it does not, instead of quietly probing garbage.
- Do not repair a truncated asset id by guessing. A dead Unsplash id differs from the live one by a single
  character; find a working URL for the SAME asset elsewhere in the tree (the article's own hero, the same
  page's other reference) rather than inventing an id.
- Prefer reusing an image already live in the tree over picking a fresh remote URL: the existing one is
  already verified.
- A 200 on one image proves nothing about the page. Report the count: `N of N decode, 0 broken`.
