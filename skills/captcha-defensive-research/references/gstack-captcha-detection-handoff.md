# GStack CAPTCHA detection and handoff

Updated: 2026-04-29

## Goal

Help Hermes/OpenClaw avoid getting stuck at CAPTCHA gates while staying browser-first and non-bypass:
- use GStack browser or another visible/stateful browser path,
- identify the provider and the action that triggered the challenge,
- try clearing the gate once through the normal browser flow, then wait briefly,
- hand off with evidence if verification is still blocking,
- do not use headless Python cracking, OCR puzzle solving, solver APIs, solver extensions, stealth/proxy/fingerprint evasion, or human-mouse simulation.

## Detection signals

Use page text, accessibility tree, scripts, iframes, forms, and screenshots to classify the gate.

Provider signals:
- reCAPTCHA: `g-recaptcha`, `grecaptcha`, `google.com/recaptcha/api.js`, `g-recaptcha-response`, or iframes under `google.com/recaptcha`.
- Cloudflare Turnstile: `cf-turnstile`, `challenges.cloudflare.com/turnstile/v0/api.js`, `cf-turnstile-response`, or Turnstile challenge text.
- hCaptcha: `h-captcha`, `js.hcaptcha.com/1/api.js`, `h-captcha-response`, or iframes under `hcaptcha.com`.
- Generic bot gate: text like `verify you are human`, `are you human`, `unusual traffic`, `suspicious activity`, `checkpoint`, or `verify your identity`.

## Browser-first workflow

1. Use GStack browser for navigation and screenshots. Prefer a logged-in/stateful visible browser when Max expects continuity.
2. Record the original user goal and the exact page action that triggered the gate.
3. Detect the provider using the signals above.
4. Capture evidence: URL, timestamp, screenshot path, provider guess, visible challenge text, iframe/script signal, and prior action.
5. Try clearing the gate once through the normal browser flow. This may include one click on a visible checkbox or repeating the submit/click/navigation that led to the gate. Do not answer image/audio/text puzzles, do not loop attempts, and do not add evasion.
6. Wait 10-20 seconds for passive or non-interactive verification to complete.
7. If the page clears, continue the task and record that the gate cleared passively.
8. If still blocked, stop and hand off in the same browser context. Ask Max for manual completion, a reusable authenticated browser state, or an owned/staging test-key path.

## Owned app path

For local, staging, CI, or explicitly authorized owned apps:
- use provider test keys or staging-only controls,
- verify server-side token checks, hostname/action matching, expiration, replay handling, logging, and fallback UX,
- test pass and fail paths,
- keep production secrets and production CAPTCHA controls out of automated tests.

## Public-site path

For third-party/public sites:
- do not solve the challenge,
- do not call solver marketplaces,
- do not install solver extensions,
- do not add stealth/proxy/fingerprint/human-mouse evasion,
- do not use headless Python cracking,
- hand off after one normal browser attempt and wait.

## Community research notes before implementation

Reddit and X search on 2026-04-29 points toward a practical pattern:
- Same-session human handoff is the main reliability pattern. Browser agents commonly fail at CAPTCHA, MFA, login walls, or weird UI states; the useful fix is a pause/resume handoff in the same browser context, not a solver pipeline.
- Keep the browser session alive during handoff. If the human solves or approves in a different browser/window, the agent can lose cookies, DOM state, or the exact blocked flow.
- Persist auth state when appropriate. For recurring owned or authorized workflows, a saved browser profile/storage state is more stable than repeatedly hitting login/CAPTCHA gates.
- Capture evidence continuously enough to debug: screenshots, DOM snapshots, console/network logs, URL, timestamp, and the triggering action.
- Prefer real APIs where available. Browser agents are brittle compared to official APIs, especially for authenticated or protected flows.
- X/social search had weaker CAPTCHA-specific signal than Reddit; useful public X-adjacent signal is about real browser sessions, browser sign-in flows, and provider-backed browser infrastructure rather than CAPTCHA cracking.

Sources:
- https://www.reddit.com/r/aiagents/comments/1n3fkf6/human_in_the_loop_for_computer_use_agents_instant/
- https://www.reddit.com/r/AI_Agents/comments/1sffwpl/the_tap_a_human_on_the_shoulder_pattern_for/
- https://www.reddit.com/r/LangChain/comments/1s9hgxi/what_do_you_do_when_your_agent_gets_stuck_on_a/
- https://www.reddit.com/r/WebAfterAI/comments/1syw3nu/ai_agents_are_no_longer_black_boxes_new/
- https://www.reddit.com/r/AI_Agents/comments/1swsz8s/what_are_people_using_browser_based_agents_for/
- https://docs.x.com/x-for-websites/log-in-with-x/guides/browser-sign-in-flow
- https://x.com/therealdanvega/status/2036559022346948639
- https://x.com/grok/status/2042969752465723656

## Web research notes

Official provider docs show reliable client-side identifiers:
- Google reCAPTCHA v2 renders via `https://www.google.com/recaptcha/api.js` and a `g-recaptcha` element with `data-sitekey`.
- Cloudflare Turnstile renders via `https://challenges.cloudflare.com/turnstile/v0/api.js` and `cf-turnstile` elements with `data-sitekey`; it can also create a `cf-turnstile-response` form field.
- hCaptcha renders via `https://js.hcaptcha.com/1/api.js` and an `h-captcha` element with `data-sitekey`; passed challenges produce `h-captcha-response`.
- Frame-aware browser tools matter because these widgets commonly render in iframes.

Sources:
- https://developers.google.com/recaptcha/docs/display
- https://developers.cloudflare.com/turnstile/get-started/client-side-rendering/
- https://developers.cloudflare.com/turnstile/get-started/client-side-rendering/widget-configurations/
- https://docs.hcaptcha.com/
- https://playwright.dev/docs/frames
