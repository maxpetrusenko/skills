# Personal Data Broker Removal Playbook

Use when Max asks to do “what’s in the image” about removing personal information from people-search/data-broker sites.

## Core approach

1. Web-search first for current official removal paths and indexed exposure for the person/name.
2. Kill source leaks before broker forms. Public gists, repos, docs, PDFs, old pages, and cached files can repopulate brokers and search results.
3. Treat broker removal as identity/PII handling:
   - Report findings with PII redacted (`[address]`, `[phone]`, `[DOB]`, `[email]`).
   - Do not paste raw street addresses, phone numbers, dates of birth, or emails into chat unless the user explicitly asks and the channel is safe.
   - Do not bypass CAPTCHA, phone verification, email confirmation, or identity checks.
4. Use official opt-out/privacy paths when possible; third-party “guides” are useful only to discover the official path.
5. Add monitoring, because brokers repopulate.

## High-value broker paths observed 2026-05

- RocketReach: `https://rocketreach.co/remove-profile`
  - Enter associated email; if matched, RocketReach sends a verification email. May redirect to `remove-profile/info-required` for additional ownership info.
  - Official help confirms no account is required and removal completes via verification email when matched.
  - Follow-up contact: `privacy@rocketreach.co`.
- ZoomInfo: `https://privacyrequest.zoominfo.com/remove/verify`
  - Official Trust Center says Request Removal deletes individual profile and acts as opt-out of sale/sharing for profile data.
- Whitepages: `https://www.whitepages.com/suppression-requests`
  - Requires exact listing URL and phone-call verification with a code.
- Spokeo: `https://www.spokeo.com/optout`
  - Requires exact listing URL, email, and reCAPTCHA; each unique listing URL must be opted out individually.
- BeenVerified: official footer/help points to `https://www.beenverified.com/faq/opt-out/` and support email `support@beenverified.com`; older support article URLs may 404.
- MyLife: current public guides commonly point to an official opt-out/request flow or `membersupport@mylife.com`; verify current official page before acting.
- Apollo: `https://www.apollo.io/privacy-policy/remove`
  - Requires a business email and sends verification information. Treat as Max-confirmation-required: agents/cron may discover the listing and prepare a private handoff, but must not submit beyond allowed fields, bypass verification, or mark removed until Max completes the email/verification step or Apollo confirms removal.

## Automation pattern

For daily/weekly monitoring, create a read-only cron job that searches exact-name and broker-focused queries, compares with prior results, and reports only actionable changes. The job must not submit forms, send emails, create accounts, bypass challenges, or print raw PII.

When a removal needs CAPTCHA / press-and-hold / phone / email verification, create or update a private local handoff file under `~/.hermes/privacy/` with exact broker/profile URLs and step-by-step instructions. If Max is using a phone-reachable Hermes WebUI, copy that private handoff to the WebUI host and `chmod 600` it so the mobile session can continue without raw PII in Telegram.

Suggested report shape:

- Status: clean / action needed / blocked
- Findings: redacted bullets with domain and reason
- Recommended action: 1–3 concrete next steps

## Pitfalls

- The Instagram-style advice “they are legally required to delete; just request it” is directionally useful but incomplete. Most flows need exact listing URLs, CAPTCHA, email confirmation, phone verification, or identity proof.
- Do not mark broker cleanup as “removed” just because the request flow was started. Use `pending` for submitted-but-unconfirmed and `blocked` for CAPTCHA/email/phone/identity verification handoffs.
- Spokeo-style pages can expose the exact actionable profile URL in page JSON-LD even when the visible UI is summarized. Extract the profile URL, keep it in a private tracker, and use it in the official opt-out form.
- For phone/WebUI continuation, keep exact listing URLs in private files and point Max's mobile Hermes session at the file path; do not paste exact people-search profile URLs into Telegram unless explicitly requested.
- Keep chat/Telegram reports redacted. Put exact listing URLs and raw broker evidence in a local/private report; do not paste raw addresses, phones, DOBs, or exact people-search profile URLs into public/user-visible chat unless explicitly requested.
- Manual removal is whack-a-mole. If the user wants comprehensive cleanup, recommend an ongoing removal service category (Optery/DeleteMe/EasyOptOuts/Kanary-style) or a dedicated privacy-email workflow, not a one-time sweep.
- Gmail/Inbox access is needed to finish many removals. If unauthenticated, say so and ask the user to click confirmations or set up an approved sender/inbox path.

## Field notes

- See `references/data-broker-removal-2026-05-15.md` for session-specific broker quirks: Spokeo JSON-LD profile URL extraction, RocketReach info-required behavior, ZoomInfo reCAPTCHA verification, PeopleConnect portal behavior, and local-private reporting pattern.