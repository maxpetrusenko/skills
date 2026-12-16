# 2026-04-29 notifications like-guard + reconnect note

Context: bounded X notifications triage pass via headed gstack browser.

What happened:
- Initial `browse status` was `Mode: launched`; `browse connect` restored headed mode and notifications were authenticated.
- Navigating to an exact status URL later caused browse to start/fall back again; the direct status page showed logged-out shell text even though the notification feed had been authenticated before.
- A first like attempt on `https://x.com/Peter_Soida/status/2049400910489792764` returned `{"result":"not-found","cells":0,...}` with login/"Something went wrong" body text.
- The shell helper did not branch hard on `result == marked`; it continued to `browse click '[data-hermes-like="1"]'`, which timed out because no marker existed.
- Recovery: check `browse status`, run `browse connect` again, return to the original feed (`notifications/mentions`), wait for `cellInnerDiv`, rerun marker, click only after `{"result":"marked"}`, then verify `{"result":"already-liked"}`.

Reusable lesson:
- In notification like helpers, branch explicitly on the marker JSON result before clicking. Do not rely on a failed parser/assertion unless `set -e` is active.
- If a marker returns `not-found` with `cells: 0` and login/error body text, treat it as browser-mode/auth/hydration drift, not as proof the target disappeared. Reconnect headed browse and return to the exact feed where the target was extracted.
- Continue to log only new or changed outcomes; this run skipped duplicate logs for already-recorded low-signal items and logged the new `@LorenzoSOH147` no-response plus changed `@Peter_Soida` liked outcome.
