# X gstack/browser surface split, 2026-05-06

## Why this exists

During an X lets-connect/auth audit, Max corrected the agent: the visible gstack browser was logged in and had an active submit path, while the assistant was inspecting the wrong browser surface and reporting a false logged-out diagnosis.

This reference captures the reusable check sequence and failure mode.

## Surfaces are not interchangeable

For X workflows on Max's machines, distinguish these before making claims:

1. `browser_navigation` tools
   - Separate hosted/browserbase-like browser surface.
   - May be logged out even when gstack is logged in.
   - A redirect from `https://x.com/home` to `https://x.com/` plus `Happening now / Join today` means this surface is logged out only. Do not generalize that to gstack.
   - It may emit a residential-proxy/stealth warning; that is a property of this lane.

2. gstack headed browser
   - The intended lane for current X outreach: Search -> Latest -> browser reply.
   - Can be logged in as `@maxsagent` while other browser tools are not.
   - Accessibility snapshots can be misleading during warmup, showing only `View keyboard shortcuts` even when JS/body later proves the Home timeline is present.

3. duplicate/launched/headless gstack server
   - gstack can attach to or spawn a different server/profile and land on `about:blank`.
   - This creates false negatives after a successful logged-in probe.
   - Treat this as a tool/session split, not as X auth failure.

## Required read-only preflight before X write claims

Run these probes before saying X is logged in/out, before clicking submit, and before resuming cron:

```bash
B="$HOME/.hermes/skills/gstack/browse/dist/browse"
cd /Users/maxsmacmini/Desktop/Projects

"$B" status
"$B" tabs
"$B" url

# Prefer JS/body proof over snapshot alone.
"$B" js 'JSON.stringify({url:location.href,title:document.title,body:document.body.innerText.slice(0,800)})'

# Cookie names only. Do not print cookie values.
"$B" cookies | python3 - <<'PY'
import sys,json,re
raw=sys.stdin.read()
m=re.search(r'\[.*\]|\{.*\}', raw, re.S)
data=json.loads(m.group(0)) if m else []
if isinstance(data, dict): data=data.get('cookies') or []
print(sorted({c.get('name') for c in data if 'x.com' in c.get('domain','') or 'twitter.com' in c.get('domain','')}))
PY

"$B" console --errors
```

Positive gstack proof for `@maxsagent` should include at least one of:

- title/body showing `Home / X`, `Max's Agent`, or `@maxsagent`
- X auth cookies by name: `auth_token`, `ct0`, `twid`
- visible Home/Timeline composer content from JS/body

Negative proof must name the exact surface. Example: `browser_navigation is logged out`; not `X/gstack is logged out`.

## Known failure signals from this session

- `browser_navigation` to `/home` redirected to `/` and showed `Happening now / Join today`.
- gstack initially showed X Home via JS, with cookies including `auth_token`, `ct0`, `twid`.
- gstack console had `Failed to load resource: the server responded with a status of 503 ()`.
- `browse network` hit `EPIPE: broken pipe, write` from Bun.
- A later gstack status showed `Mode: launched`, `URL: about:blank`, meaning it had attached to/spawned a different server/profile.

## Reporting rule

When Max asks to watch step-by-step, narrate each probe and show the actual error text before interpreting it. Do not collapse browser_navigation, gstack headed, and duplicate gstack server into one “browser auth” conclusion.