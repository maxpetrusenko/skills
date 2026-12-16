# Social Poster screenshot and Reddit CAPTCHA failure mode

Use this reference when Social Poster posts to X from RSS/Reddit/article feeds and attaches screenshot fallback media.

## Session trigger

A Social Poster-generated X post attached an image of Reddit's blocker page instead of the intended Reddit AMA content:

- X status: `https://x.com/petrusenko_max/status/2049564493810634945`
- Visible media: Reddit `Prove your humanity` page with unchecked `I'm not a robot` reCAPTCHA checkbox
- Evidence screenshot captured locally during review: `/Users/maxpetrusenko/.hermes/cache/screenshots/browser_screenshot_7c5c0948c5d74b778284e7c894ce379e.png`

## Root cause pattern

Social Poster can fall back from feed/OG media to a live browser screenshot. On third-party sites, unauthenticated headless browser capture may screenshot the blocker state rather than the real content. Treat this as invalid media, not a postable image.

Relevant local project paths from this session:

- `/Users/maxpetrusenko/Projects/social-poster/src/lib/pipeline/feed-engine.ts`
  - `resolveStoryImageUrl()` falls through to `screenshotFallback()`.
  - `screenshotFallback()` calls `captureScreenshotSafe()` and returns the resulting local/R2 screenshot URL.
- `/Users/maxpetrusenko/Projects/social-poster/src/lib/screenshot.ts`
  - launches headless Chrome via `puppeteer-core`
  - captures whatever page state is visible after navigation/wait

## Correct handling

Do not try to automate-click third-party CAPTCHA checkboxes. For Reddit/X/LinkedIn/etc. CAPTCHA or challenge states:

1. Stop using that screenshot as media.
2. Capture artifacts for debugging: URL, title, screenshot path, optional HTML/console/network details.
3. Use human-authenticated browser handoff only if the task truly requires that page view.
4. Prefer API/RSS/JSON extraction or source-provided preview images over browser screenshots.
5. If no clean media exists, post link-only, generate a simple first-party card, or ask for/manual provide a screenshot.

## Reddit-specific better path

For Reddit posts, prefer public JSON/RSS extraction before browser screenshot fallback. A browser-like user-agent matters.

Example probe that worked for the failed AMA case:

```bash
python3 - <<'PY'
import urllib.request, json
url='https://www.reddit.com/r/LocalLLaMA/comments/1sz2y76/ama_with_nous_research_ask_us_anything/.json?raw_json=1&limit=1'
req=urllib.request.Request(url, headers={'User-Agent':'social-poster-review/1.0 (by u/maxpetrusenko)'})
with urllib.request.urlopen(req, timeout=15) as r:
    data=json.load(r)
post=data[0]['data']['children'][0]['data']
print(post['title'])
print(post.get('selftext','')[:500])
print(post.get('score'), post.get('num_comments'))
print(post.get('preview',{}).get('images',[{}])[0].get('source',{}).get('url'))
PY
```

For the session case, Reddit JSON returned title, selftext, score/comment count, permalink, and a preview image URL. That was enough to avoid browser screenshotting entirely.

Reddit RSS for a specific post also returned content with a user-agent:

```bash
curl -A 'social-poster-review/1.0 (by u/maxpetrusenko)' \
  'https://www.reddit.com/r/LocalLLaMA/comments/1sz2y76/ama_with_nous_research_ask_us_anything/.rss'
```

## Challenge/media validation signals

Reject screenshot media if page text/title/DOM includes any of:

- `Prove your humanity`
- `I'm not a robot`
- `reCAPTCHA`, `grecaptcha`, `google.com/recaptcha`, `gstatic`
- `hcaptcha.com`, `h-captcha`
- `turnstile`, `cf-chl`
- login wall, cookie/consent wall, `blocked`, `unusual traffic`, `verify you are human`

## Regression guard to add in Social Poster

Before returning screenshot fallback media:

- inspect page title/body text/known challenge selectors before `page.screenshot()`
- if challenge/login/consent wall is detected, return `null` and log structured reason `challenge_detected`
- keep artifact path for debugging, but never expose it as publishable media
- add a final publish-time media gate for screenshot-origin media

## Reporting expectation

For future Social Poster/X runs that attach browser-captured media, final report/action log should include:

- intended source URL
- media source type: feed image / OG image / Reddit JSON preview / screenshot fallback / generated card
- screenshot evidence path if browser capture was used
- validation result: clean / rejected challenge / rejected login / rejected blank/interstitial
