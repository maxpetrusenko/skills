# Data broker removal field notes — 2026-05-15

Session-specific notes from Max Petrusenko broker cleanup. Keep this as operational detail under the class-level personal data broker removal playbook.

## Practical findings

- Source leak removal can be the highest-leverage first move. A public GitHub Gist exposing PII was deleted and verified with HTTP 404 before broker form work.
- Spokeo public search pages may expose exact opt-out profile URLs in JSON-LD (`people-json-ld`) even when the visible page is paywalled or summarized. Extract the `url` field and use it for `https://www.spokeo.com/optout`.
- Spokeo opt-out requires: exact profile URL, email address, confirmation email, and may involve reCAPTCHA. Do not bypass CAPTCHA or email confirmation.
- Whitepages suppression path (`/suppression-requests`) accepts a profile URL first and then proceeds through multi-step verification. Direct listing discovery may 403; do not claim removal unless the final confirmation is reached.
- ZoomInfo privacy removal (`privacyrequest.zoominfo.com/remove/verify`) loads a recaptcha-backed verification flow. Treat as user handoff unless authenticated inbox/browser verification is available.
- RocketReach removal can redirect to `remove-profile/info-required`; monitor the user's inbox for follow-up or ask the user to complete the verification email.
- MyLife current privacy policy lists `privacy@mylife.com`, `membersupport@mylife.com`, and `support@mylife.com`; official opt-out page URLs drift, so verify live pages each time.
- PeopleConnect/PeopleFinders/Intelius-style suppression portal (`suppression.peopleconnect.us/login`) may load as JS-only/empty in extraction; expect email/login verification.

## Reporting pattern

- Keep chat reports PII-light: domain, status, categories exposed, blocker, next action.
- Store exact broker profile URLs in a private local tracker/report, not in Telegram or public docs.
- If Notion is available but write access fails, save a local report and mention the Notion permission failure rather than losing the audit trail.

## Removal completion criteria

Only mark a broker as removed when one of these is true:

1. The broker confirms removal/submission completion after verification; or
2. The exact public listing URL returns not found/removed from a fresh request; or
3. The broker states processing is pending and gives a case/confirmation ID — mark as pending, not removed.

Anything blocked by CAPTCHA, phone verification, or email confirmation is `blocked`, not `done`.
