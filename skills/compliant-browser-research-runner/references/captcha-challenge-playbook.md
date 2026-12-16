# CAPTCHA and Challenge Playbook

Use this reference with `compliant-browser-research-runner` when a browser flow hits a challenge page or anti-bot interstitial.

## Goal

Handle challenge states in a way that is operationally useful, compliant, and repeatable:
- detect the challenge quickly
- identify the likely provider
- capture evidence
- choose the right next step
- avoid looping or escalating suspicious behavior

## Default mindset

For third-party sites, a challenge page is usually a stop or handoff point.
For apps you control, it is a testability and verification problem.

## Response modes

### 1. Third-party site, research or operator workflow
Use this when the target is X, Reddit, LinkedIn, a commerce site, or any other external property you do not control.

Recommended response:
1. Stop risky automation immediately.
2. Capture evidence.
3. If the task is legitimate and high-value, hand off to a human.
4. Resume only after the human completes the challenge and the page is back in a normal state.
5. If the site shows lock, suspicious activity, or repeated challenge loops, hard stop.

Do not add stealth tweaks, proxy churn, or fake-human behavior as the default response.

### 2. App you control, test or staging workflow
Use this when you own the app or have explicit authority over the environment.

Recommended response:
1. Identify the provider.
2. Check whether provider test keys exist.
3. Check whether challenge-disable flags exist in dev or staging.
4. Validate backend verification separately from UI challenge interaction.
5. Keep one manual smoke test if you need to verify production-like UX.

## Artifact checklist

When a challenge appears, capture:
- timestamp
- URL
- page title
- screenshot path
- HTML snapshot path
- browser console errors
- relevant network failures or challenge endpoints
- last action attempted
- session/profile name
- provider guess and confidence

## Provider clues

These are heuristics, not guarantees.

### Cloudflare Turnstile
Common clues:
- script or iframe containing `turnstile`
- Cloudflare challenge/interstitial patterns
- `cf-chl` style parameters or related challenge assets

Suggested next step:
- on owned apps, switch to test keys or test environment handling
- on third-party sites, stop or hand off

### hCaptcha
Common clues:
- script or iframe containing `hcaptcha.com`
- widget containers mentioning `h-captcha`

Suggested next step:
- on owned apps, use test keys if available
- otherwise capture and hand off

### reCAPTCHA
Common clues:
- script or iframe containing `google.com/recaptcha` or `gstatic`
- DOM references to `grecaptcha`

Suggested next step:
- same as above

### Arkose Labs / FunCaptcha
Common clues:
- references to `arkoselabs`
- enforcement or challenge frames
- challenge steps that feel like account-security verification rather than a simple checkbox

Suggested next step:
- usually treat as high-risk boundary on third-party sites
- prefer human takeover or hard stop

### DataDome
Common clues:
- challenge/interstitial patterns mentioning DataDome
- bot-management pages with gating before the real page loads

Suggested next step:
- treat as a hard boundary for unattended third-party automation

## Gstack-first workflow

Use gstack browse to:
1. navigate with a persistent session
2. inspect the DOM and interactive tree
3. capture screenshots and annotated snapshots
4. inspect console and network output
5. pause and hand off when needed
6. resume and verify that the page returned to a normal state

Useful commands:
- `snapshot -i`
- `snapshot -a -o /tmp/challenge-annotated.png`
- `console --errors`
- `network`
- `html`
- `cookies`
- `handoff`
- `resume`

## Stop conditions

Hard stop when you see:
- account lock or suspicious activity messages
- repeated redirects back into challenge state
- 403 or 429 patterns that persist after one bounded retry
- challenge pages that reappear immediately after human solve
- forced verification or checkpoint flows that imply account risk

## Decision table

| Situation | Next step |
| --- | --- |
| Owned app in dev/staging | Use test key, disable challenge if appropriate, test backend verification |
| Owned app in prod-like smoke test | Use manual solve for one smoke test, capture UX evidence |
| Third-party site, legitimate one-off task | Human handoff if worth it |
| Third-party site, repeated challenge/lock | Hard stop |
| API exists for task | Prefer the API over browser interaction |

## What not to optimize for

Do not optimize this workflow around:
- stealth browser claims
- fingerprint spoofing checklists
- proxy rotation recipes
- solver API farms as a default response
- fake-human motion gimmicks

Those may exist in the wild, but they do not belong in a compliant research runner skill.
