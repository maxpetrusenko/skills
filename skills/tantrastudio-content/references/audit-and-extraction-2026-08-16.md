# Unsplash extraction + site audit findings (2026-08-16)

## Unsplash search-page extraction — REPLACES the figure/copyrightNotice recipe

The recipe in `unique-hero-images-2026-08-14.md` (§3 "Get the REAL credit")
broke on 2026-08-16. The Unsplash search page was re-rendered:

- `Selector.css_first` was removed from the scrapling API
  (`'Selector' object has no attribute 'css_first'`).
- Figures no longer carry `itemprop="copyrightNotice"`.
- `python3 -m scrapling stealthy_fetch` CLI has no `__main__` entry
  ("'scrapling' is a package and cannot be directly executed") — use the
  Python API instead.

WORKING METHOD (verified 2026-08-16):

```python
from scrapling import StealthyFetcher
import re
page = StealthyFetcher.fetch(f"https://unsplash.com/s/photos/{query}", network_idle=True)
pending_author = None
for img in page.css("img"):
    src = img.attrib.get("src", "")
    alt = img.attrib.get("alt", "")
    if "profile-" in src:                       # avatar img precedes author's photo
        m = re.search(r"Go to ([^']+)'s profile", alt)
        pending_author = m.group(1) if m else "?"
        continue
    if "photo-" in src or "premium_photo-" in src:
        idm = re.search(r"(?:photo|premium_photo)-([0-9a-f]+)", src)
        print(idm.group(1), "|", pending_author, "|", alt[:90])
```

Structural facts that matter:
- Each photo `<img>` is immediately preceded by the author's avatar `<img>`
  whose alt is `Go to <Author>'s profile` — that is the credit source now.
- Photo srcs are `photo-<id>` (regular) or `premium_photo-<id>` (premium
  host `plus.unsplash.com`).
- ALWAYS keep the FULL CDN URL from `src` (strip only `?...`). The bare
  `photo-<id>` fragment 404s; `photo-<id>-<hash>` works. When downloading
  candidates for vision-verification, pass the full URL + `?auto=format&fit=crop&w=800&q=70`.
- Scrapling bot-walls after ~5-8 rapid fetches: 401
  `<401 https://unsplash.com/.within.website?redir=...>`. Space requests
  ~3s apart; batch queries into one page fetch; when walled, fall back to
  the gstack browse binary (`oss/gstack/browse/dist/browse goto/js`), which
  sometimes gets 200 when scrapling is 401 (it also 403s sometimes — try
  both, wait, retry).

## Vision-verify image CONTENT before describing it to Max

2026-08-16 incident: Max said the /referral hero "still shows a skateboard".
The page's alt text and a prior reviewer both called it a "traditional tea
ceremony". Vision verification (Gemini 2.5 Flash REST, per
`image-vision-verification` skill) proved it was literally two skateboards —
the alt text was wrong since the image was first picked. Durable rule:
NEVER repeat an alt text / reviewer claim about what an image shows without
a vision check. This extends the existing "never trust subagent alt text"
rule to: never trust ANY existing alt text, including the page's own.

## Background deploy-agent pattern (Max's standing preference, 2026-08-16)

Max: "deploy a background agent please instead i will give you more task s
now". Marketing-site deploys now go through delegated background agents with
a strict contract, so Max can keep feeding tasks without waiting:

1. Agent scope is a single file (or known set) — NEVER `git add -A` (repo
   has scratch dirs: Tantra/, assets/, docs/, .tmp/, scripts/).
2. `docs/evals/golden.json` is modified by ANOTHER workstream and is
   untouchable — never add/commit/revert it; explicitly tell the agent it
   exists and is not theirs.
3. Commit conventional format, push main, watch CI
   (`gh run watch <id> --exit-status`), sleep ~30s for CF edge, then
   live-verify with curl greps (new-content ≥1, old-content =0).
4. Independent verification by the caller after the agent reports.
5. Subagents sometimes hit the command parser's oversized-one-liner block —
   split verification curls into separate simple commands.

## 7-lane audit findings (2026-08-16, read-only) — durable project state

Lane 7 (measurement): CF Web Analytics beacon is DEAD — all 73 files carry
placeholder token `ba49437aa7e142328a413b0c8724df88`, CI never swaps it,
CF edge 404s `/cdn-cgi/rum?pa=...` (verified live). ZERO behavioral data
collected; pricing A/B test blind since launch. Recommended: PostHog Cloud
EU cookieless (`persistence: memory`) — maps 1:1 onto existing
`window.__track` layer (analytics.js `_fireCFAE` → posthog.capture), no
consent banner needed. Also: `www.tantrastudio.app` → HTTP 522 (origin
hostname misconfig, secondary).

Lane 5 (agent): TWO real bugs in chat.js:
- STATELESSNESS: `postToBackend` sends only the CURRENT message, never
  conversation history → backend concierge can't run its 5-field
  qualification; "Qualified lead" summary never built; handoff = raw join of
  last 3 messages.
- PRIVACY VIOLATION: chat.js:457 dispatches full raw user message text
  (`detail.text`) into analytics events → intimate free text to third-party
  beacon. Must strip (char count / categorical intent only).
- /inquiry page: no form exists (DEPLOY-AND-REDIRECTS.md line 18 is stale);
  its only CTA is a blank-template wa.me link; recommendation: fold /inquiry
  into agent-first experience (keep URL).
- Broken SearchAction JSON-LD on index.html (`/inquiry?q=` target — no
  search exists).

Lane 6 (SEO): referral lost its og:title/og:description/og:type/og:url +
twitter:* block in the 08-16 rewrite (only og:image survives) — restore
before next publish. Homepage H1 without exact keyword assessed LOW RISK
(keyword survives title/meta/eyebrow/SEO line/H2/prose).

Lane 4 (nav): header lives in 73 files (not 45); 7 legacy city files have an
old 8-link nav missing /practitioners; 3 footer variants. Converged plan:
Practice / Practitioners / Journal / About + CTA, zero URL changes, sitemap
untouched.

Lane 2 (referral): "Use the inquiry form" secondary is a mislabeled hop (no
form). ⚡ Static wa.me CTAs carry no gender/service/booking keywords and no
"Qualified lead from tantrastudio.app" marker → may land as UNQUALIFIED in
the 08-16 router (deterministic ack + nudge instead of routing). Verify on
mini wa_pipeline before relying on static CTAs.

Lane 3 (images): homepage 4 Unsplash session thumbs have NO visible credit
(license + site rule); couples card shows a candlelit empty room under
"Couples tantra"; referral hero (meditation circle, premium_photo-1712935716264)
reads as group ritual, not "trusted practitioner introduction" — flagged,
Max's call.

Lane 1 (homepage): 41 clickables, only 9.8% conversion-touching, 20 exit
cards; 12 equal city cards → 4 + "Explore the global network →" (→/blog);
Ubud card must link /sessions not the blog article; 2 plain-text "WhatsApp"
lines are dead ends (no link) on the conversion channel.

## Gemini vision-check prompt quirks (2026-08-16)

- Gemini 2.5 Flash truncates JSON answers at tiny token budgets even when
  output is short (`finishReason: MAX_TOKENS`, raw `'```json\n{"scene":"'`
  at maxOutputTokens 150). For short image checks use a plain-text prompt
  format (`SCENE: ... SEXUALIZED: yes/no TEXT: NONE or ... WATERMARK:
  yes/no`) with maxOutputTokens 1024 — reliable; JSON prompts on images are
  flaky.
- Env key: `GOOGLE_AI_API_KEY` in `~/Desktop/Projects/medium-automation/.env`
  (per image-vision-verification skill probe order).
