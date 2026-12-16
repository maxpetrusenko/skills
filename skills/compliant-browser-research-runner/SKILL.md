---
name: compliant-browser-research-runner
description: Robust browser + research workflow for persistent sessions, search-first retrieval, bounded retries, challenge detection, and Telegram alerts. Use when the goal is reliable site interaction with low churn and explicit stop conditions, not stealth or bot-evasion.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [browser, playwright, firecrawl, agent-browser, telegram, research, reliability, session-persistence]
---

# Compliant Browser Research Runner

Use this skill when you need a robust browser workflow that:
- reuses sessions instead of logging in constantly
- prefers search/extract APIs before opening a browser
- captures evidence on failure
- stops immediately on challenge, rate-limit, or suspicious-auth flows
- alerts the user on Telegram when human takeover is needed

This skill is for reliability and low-churn automation.
It is NOT for stealth plugins, anti-detect browsers, fingerprint spoofing, proxy rotation for evasion, or fake-human behavior meant to bypass platform defenses.

## Default stack

- Research/search layer: Firecrawl first when available
- Browser layer: Playwright persistent context
- Primary operator/browser QA layer: gstack browse for session reuse, snapshots, screenshots, handoff, and resume
- Optional operator CLI: `agent-browser`
- Alerts: Telegram bot message with failure summary and artifact paths
- Language: Node.js / TypeScript preferred

## Core policy

### Positioning on CAPTCHAs and challenge pages
Treat CAPTCHA and anti-bot challenges as workflow boundaries, not trophies.
For this skill:
- use gstack/browser tooling to detect, classify, document, and hand off challenge states
- use human takeover when a legitimate workflow requires it
- use provider-supported test keys or challenge-disable paths only on apps you control
- do not turn this skill into a stealth, spoofing, or anti-detect playbook
- do not default to third-party solver APIs for bypassing protections on third-party sites

This skill may mention the existence of solver APIs and community patterns for situational awareness, but the executable workflow here is:
1. detect challenge
2. classify provider if possible
3. capture artifacts
4. decide between test-mode handling, human handoff, or hard stop
5. resume only when safe and appropriate

Operational note from live runs:
- if a third-party login form triggers Google reCAPTCHA and escalates from the checkbox into an image-selection challenge, treat unattended automation as blocked
- if the page also shows site-side reCAPTCHA quota/configuration issues or returns an "Incorrect captcha" message after scripted submit, do not keep hammering retries
- preferred recovery is one manual solve in a persistent browser profile, then reuse the saved session/storage state on later runs

### 1. Search first, browser second
Before opening a browser, ask:
- Can Firecrawl/web search/extract answer this?
- Is the target page public and extractable?
- Is real interaction actually required?

If Firecrawl/web_extract returns a quota/credit failure, do not keep retrying it in the same run. Switch to browser DOM extraction, direct HTTP, OCR, or another available research path and record the quota failure briefly.

Use the browser only when:
- the page is JS-heavy and extract/search failed
- auth-gated content is required
- the task requires multi-step interaction

### 2. Reuse state aggressively
- Keep one persistent profile per platform/account/workflow
- Save storage state after successful login
- Reopen the same profile for future work
- Avoid fresh login attempts unless state is clearly invalid
- Deduplicate repeated navigations/searches

### 3. Bounded retries only
- Use exponential backoff with jitter
- Retry reads/navigation sparingly
- Never hammer auth repeatedly
- Maximum one relogin attempt before escalation

### 4. Hard-stop conditions
On any of these, STOP and alert the user:
- CAPTCHA or challenge page
- suspicious login / checkpoint / verification prompt
- HTTP 403/429 patterns or rate-limit interstitials
- repeated redirect loops
- unexpected logout right after restored session
- account warning / restricted action notice

Do not continue poking the site after a hard-stop.

### 5. Capture evidence before exit
On hard failure, collect:
- current URL
- page title
- screenshot path
- HTML snapshot path
- browser console errors
- last actions attempted
- session/profile name
- timestamp

## Preferred workflow

### Phase A — Research / retrieval
1. Try `web_search` / Firecrawl / `web_extract`
2. If GitHub or docs are the source, prefer direct extraction over browser automation
3. For Reddit/X/LinkedIn, prefer search/indexed/public pages before direct browsing
4. For Reddit subreddit monitoring or daily ingestion, prefer the subreddit RSS feed before browser automation. Use a browser-like User-Agent on `curl`/HTTP fetches; plain default curl can return Reddit's "blocked by network security" HTML instead of XML. Verify by parsing the fetched feed content directly before wiring it into a larger pipeline.

### Phase B — Browser session bootstrap
1. Pick a stable profile directory, e.g. `~/.hermes/browser-profiles/<workflow>`
2. Launch Playwright with `launchPersistentContext`
3. Restore saved storage state if you keep a separate snapshot
4. Open one tab only unless multiple tabs are necessary
5. Wait for meaningful readiness, not blind sleeps

### Phase C — Interaction
- Use stable selectors / accessible roles / labels
- Re-check page state after each navigation-changing action
- Serialize risky actions
- Log every important step

### Phase D — Failure handling
- Detect challenge signals early
- Capture artifacts
- Send Telegram summary
- Exit with a clear failure reason

### Phase E — Challenge handling modes
When a challenge is detected, pick exactly one mode:

1. Third-party site, supervised task
- capture artifacts
- use gstack handoff/resume or equivalent human takeover
- continue only if the task remains legitimate and the page returns to a normal state

2. Third-party site, account risk or repeated challenge state
- hard stop
- do not keep probing the flow

3. App you control, dev or staging
- use provider-supported test keys or explicit disable paths
- validate backend verification separately from the browser puzzle

4. App you control, prod-like smoke test
- prefer one manual solve for UX validation
- do not build the workflow around automatic solving

## Playwright guidance

Prefer Playwright for real workflows because it gives you:
- persistent browser contexts
- traces/screenshots
- event hooks for console/page errors
- strong waiting primitives

Use patterns like:
- `chromium.launchPersistentContext(userDataDir, options)`
- `page.waitForLoadState('domcontentloaded')`
- locator-based actions instead of brittle CSS chains
- screenshot + trace on failure

Avoid:
- arbitrary long sleep chains as the main sync strategy
- login loops
- parallel tabs against one fragile authenticated flow

## agent-browser guidance

`agent-browser` is useful when you want:
- a CLI operator surface
- accessibility-tree snapshots with `@eN` refs
- simple persistent session naming

Recommended uses:
- exploration
- snapshots
- deterministic click/fill flows
- quick auth-state reuse

## Telegram alert contract

Send a Telegram alert on hard-stop with:
- workflow name
- failure type
- URL
- title
- timestamp
- screenshot path
- html path
- short reason

Example message shape:

```text
[browser-runner] hard stop
workflow: reddit-research
reason: challenge_detected
url: https://www.reddit.com/login
title: Reddit
screenshot: /tmp/browser-runner/reddit-research-2026-04-24T10-30-00Z.png
html: /tmp/browser-runner/reddit-research-2026-04-24T10-30-00Z.html
next step: manual takeover needed
```

## Site-specific references

- `references/brave-focus-portal-school-choice.md` — using a user's existing macOS Brave session to inspect/logged-in Focus portal application availability, plus Broward/VSY School Choice public-vs-portal pitfalls, separate school-hosted Pre-K Microsoft Forms, BCPS student ID follow-up, and OCR/date extraction notes.

## Environment conventions

Suggested env vars:
- `FIRECRAWL_API_KEY` — optional research/extract layer
- `TELEGRAM_BOT_TOKEN` — required for alerts
- `TELEGRAM_CHAT_ID` — required for alerts
- `BROWSER_RUNNER_PROFILE_ROOT` — optional, defaults to `~/.hermes/browser-profiles`
- `BROWSER_RUNNER_ARTIFACT_ROOT` — optional, defaults to `~/.hermes/browser-artifacts`

## Test checklist

Before trusting a workflow, verify all of these:
1. Search-first path works without browser
2. Persistent profile reopens without relogin
3. Expired session triggers one restore attempt only
4. Challenge page triggers hard-stop on unattended third-party flows
5. Human handoff and resume work cleanly in a supervised browser session
6. Provider guess is captured in the artifact bundle when possible
7. Telegram alert includes artifact paths
8. Artifacts are actually written to disk
9. Normal navigation produces structured logs
10. Owned-app test mode works with provider test keys or challenge-disable configuration
11. Backend verification paths are tested separately from browser puzzle interaction

## Recommended starter template

Use `templates/playwright-browser-runner.mjs` for the first runnable smoke test.
`templates/playwright-browser-runner.ts` is the typed reference version if you later want to move this into a proper TypeScript project.

## Gstack challenge workflow

Use gstack browse by default when you need to investigate a live challenge or suspicious-auth state.

Recommended sequence:
1. `snapshot -i` to inspect the page state
2. `snapshot -a -o /tmp/challenge-annotated.png` to capture evidence
3. `console --errors` and `network` to inspect failures
4. `html` to inspect challenge/provider markers
5. `handoff` if a human must solve the challenge
6. `resume` and verify the page is back in a normal state

If the task targets a third-party site and the flow loops back into challenge state after handoff, stop.

For heuristics and provider clues, see `references/captcha-challenge-playbook.md`.

## Visual/custom-widget subskill guidance

For modern custom widgets that do not expose usable accessibility refs:
- start with normal browser snapshot/vision
- if the widget panel is visible but inputs/buttons are missing from the snapshot, inspect live DOM with `browser_console`
- check for custom widget classes, hidden textareas, React props, and React fiber hooks
- prefer calling the real React handlers over blind DOM mutation when the UI is state-driven
- if starter chips work but freeform composer does not, treat that as a widget/composer bug and capture the evidence rather than looping indefinitely

See `references/visual-widget-debugging.md`.

## When to split into subskills

Split this skill later into narrower subskills when patterns stabilize, e.g.:
- `playwright-persistent-sessions`
- `telegram-error-notifier`
- `firecrawl-first-research`
- `agent-browser-operator`
- `challenge-detection-and-artifacts`
- `visual-widget-debugging`

Keep this parent skill as the routing layer until the subskills are mature.
