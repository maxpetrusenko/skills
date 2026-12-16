# Medium Copy-Source Formatting (clean HTML) — verified 2026-08-14

## Problem

Pasting from a styled preview page into Medium loses ALL formatting: headings,
images, and links arrive as one plain-text blob. The v5 copy-source had real
`<h2>`/`<img>`/`<a>` elements but also heavy CSS — `p:first-of-type::first-letter`
drop caps, `.fig` div wrappers, `.status` bars, inline styles. Medium's paste
handler flattens content when it smells styled wrappers.

## Fix: clean semantic HTML copy-source

Build the copy-source with ZERO CSS classes or inline styles. Allowed tags only:

- `<h1>` title, `<p>` paragraphs (subtitle as `<p><em>...</em></p>`)
- `<h2>` section headings (Medium converts these to real heading blocks)
- `<img src="ABSOLUTE_URL" alt="...">` (Medium uploads them as image cards)
- `<a href="...">` links, `<em>`, `<strong>`, `<hr>`
- Bio + Read next block appended INSIDE `<main>` so the select range includes it

The "Select article body" button selects `h1` → `main`'s last element, so any
bio/read-next/links must be inside `<main>` or they won't be copied.

## Build steps (from v5 HTML → v8 clean)

```bash
# 1. Fetch existing page as base
curl -sL <old-url> -o /tmp/copysource.html

# 2. Python transform:
#    - remove <style> block
#    - remove .status div
#    - strip all class="" and style="" attributes from every tag
#    - rewrite src="images/X.jpg" -> src="<ABSOLUTE_BASE>images/X.jpg"
#    - append bio + Read next + canonical block before </main>
#    - keep two buttons: "Select article body" (range select) and
#      "Copy as HTML" (navigator.clipboard.write with text/html ClipboardItem,
#      fallback to select+execCommand('copy'))

# 3. Copy images into ./images/ from the article artifacts dir
cp artifacts/images/hero-*.jpg .../images/
```

## Deploy (multi-account wrangler gotcha)

```bash
cd ~/Desktop/Projects/maxpetrusenko.com/nextjs
CLOUDFLARE_ACCOUNT_ID=f56dca6ee3b28dba800f82fb63f548e0 \
  wrangler pages deploy /tmp/want-mgmt-v8-preview \
  --project-name maxpetrusenko-nextjs \
  --branch want-mgmt-previews
```

- Two Cloudflare accounts exist; non-interactive deploy REQUIRES
  `CLOUDFLARE_ACCOUNT_ID` or it errors "More than one account available".
- The Pages project is `maxpetrusenko-nextjs` (NOT `want-mgmt-previews` — that
  name is the *branch* alias, and deploying with `--project-name
  want-mgmt-previews` 404s with "Project not found").
- The alias `want-mgmt-previews.maxpetrusenko-nextjs.pages.dev` lags a few
  seconds after deploy: it can return empty 200 first. Use the raw deployment
  URL `https://<hash>.maxpetrusenko-nextjs.pages.dev/medium/<slug>/` for
  immediate verification.

## Pre-dispatch verification

```bash
code=$(curl -s -o /dev/null -w "%{http_code}" -L <live-url>); echo $code  # 200
curl -s -L <live-url> -o /tmp/live.html
grep -c "class=" /tmp/live.html          # must be 0
grep -oE "<(h1|h2|p|img|a)[ >]" /tmp/live.html | sort | uniq -c  # sanity
# every image must be 200 — relative srcs silently 404 on a different route
for i in hero section-a section-b; do
  curl -s -o /dev/null -w "%{http_code} $i\n" <live-url>/images/$i.jpg
done
grep -c "Read next" /tmp/live.html       # bio block present
```

## Worker prompt must verify formatting, not just text

PASS D (paste+verify) must capture evidence of heading BLOCKS, image CARDS,
links, and the bio/read-next presence — "body text visible" is not enough; a
plain-text paste passes that check while failing the user's real requirement.

## Related

- Article package: `~/Desktop/Projects/medium-automation/articles/youtube-want-management-modern-life-iyuw2gmnvi/`
- Copy-source v8 live at `want-mgmt-previews.maxpetrusenko-nextjs.pages.dev/medium/want-mgmt-modern-life-v8/`
