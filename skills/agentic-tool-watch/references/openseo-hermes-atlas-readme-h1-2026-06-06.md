# OpenSEO daily fallback — Hermes Atlas README H1 leakage (2026-06-06)

## Context

Daily OpenSEO project-value scan selected `hermes-ecosystem` / Hermes Atlas on the Mac mini:

- Repo: `/Users/maxsmacmini/Desktop/Projects/hermes-experiments/hermes-ecosystem`
- Live URL: `https://hermesatlas.com/`
- OpenSEO/DataForSEO status: blocked because no `DATA_FORSEO_API_KEY` was found locally, on mini, or in local Doppler `api_keys/dev`.
- Free static SEO/GEO audit path was used instead.

## What was checked

Public HTTP GETs only:

- Homepage: `200`, canonical `https://hermesatlas.com/`
- `robots.txt`: `200`, includes `Sitemap: https://hermesatlas.com/sitemap.xml`
- `sitemap.xml`: `200`, 175 URLs
- `llms.txt`: `200`
- `llms-full.txt`: `200`

Then the sitemap URLs were sampled/fetched and parsed for title, meta description, canonical, and H1 count.

## Finding

Hermes Atlas has strong machine-readable discovery, but some project detail pages expose multiple `<h1>` tags because injected README HTML still contains raw README headings below the page-level project `<h1>`.

Examples from the live/static audit:

- `https://hermesatlas.com/projects/Ridwannurudeen/hermes-council`
  - page H1: `Ridwannurudeen/hermes-council`
  - README H1: `<h1>hermes-council</h1>`
  - repo evidence: `projects/Ridwannurudeen/hermes-council.html:147`
- `https://hermesatlas.com/projects/Codename-11/hermes-relay`
  - page H1: `Codename-11/hermes-relay`
  - README H1: `<h1 align="center">Hermes-Relay</h1>`
  - repo evidence: `projects/Codename-11/hermes-relay.html:150`
- Other affected examples included `/projects/Eura-Labs/pan-ui`, `/projects/nexu-io/open-design`, `/projects/ucsandman/DashClaw`, and `/projects/kaminocorp/hermes-alpha`.

The generator already says it intends to demote README heading levels:

- `scripts/build-pages.js:108-114`: marked renderer demotes README headings during online markdown rendering.
- `scripts/build-pages.js:1252-1265`: offline reuse path demotes existing README heading tags.

But generated pages still contained raw README `<h1>` tags, so the safe recommendation was a template-level sanitizer rather than hand-fixing generated HTML.

## Best fix pattern

For static sites that inject third-party README HTML into detail pages:

1. Keep one semantic page-level `<h1>`.
2. Add a final `demoteReadmeHeadings(readmeHtml)` / HTML sanitizer at the last boundary before interpolation into the template.
3. Apply it after both:
   - online markdown rendering, around `readmeHtml = marked.parse(...)`; and
   - offline cached/reused HTML extraction.
4. Rebuild static pages.
5. Verify at least one formerly affected URL has exactly one `<h1>` before deploy.

Suggested verification target:

```bash
python3 - <<'PY'
from html.parser import HTMLParser
import urllib.request

class H1Counter(HTMLParser):
    def __init__(self):
        super().__init__()
        self.count = 0
    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'h1':
            self.count += 1

url = 'https://hermesatlas.com/projects/Ridwannurudeen/hermes-council'
html = urllib.request.urlopen(url, timeout=20).read().decode('utf-8', 'ignore')
p = H1Counter(); p.feed(html)
print(p.count)
PY
```

Expected after fix: `1`.

## Reusable lesson

When the homepage and discovery assets are healthy, sample sitemap detail pages. SEO/GEO defects often live in reusable route templates, especially pages generated from external markdown/README content. Prefer generator/template fixes over patching generated HTML.
