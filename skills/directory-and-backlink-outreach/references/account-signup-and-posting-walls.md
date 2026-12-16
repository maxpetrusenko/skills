# Account signup and posting walls (verified 2026-09-14)

Mechanics for the account-gated outreach targets, plus the two infrastructure traps that cost the most
time. Every claim here was observed directly, not inferred.

## Trap 1: gws send needs userId in --params, and fails SILENTLY

`gws gmail users messages send --json '{"raw": "..."}'` returns HTTP 400
(`Required path parameter userId is missing`) while the CLI exits without a useful error, so a naive
`json.loads(stdout).get('id')` prints `SENT id=None` and you will believe a mail went out that never did.

Always: `--params '{"userId":"me"}' --json '{"raw": "..."}'`, AND verify the send independently
(`gws gmail users messages list --params '{"userId":"me","q":"subject:<distinct phrase>"}'`) before
reporting it. A send is only real when the id comes back and is findable in Sent.

## Trap 2: the local router hijacks TLS for a few hostnames

Symptom: `doppler` and `gh api` fail with `x509: certificate signed by unknown authority`, while
`curl` to other hosts is fine. Diagnose with:
`echo | openssl s_client -connect <host>:443 -servername <host> | openssl x509 -noout -subject`
If the subject is the router (`CN=dsldevice.domain_not_set.invalid`, `O=Arris Group`), the default IPv4
path is being sent to the router (observed `remote_ip=192.168.1.254`). DNS is honest; the connection is not.

Workaround (do NOT reach for `-k`, that would hand secrets to the interceptor):
- `curl -6 ...` (IPv6 validated, `ssl=0`), or `curl --resolve <host>:443:<ipv4>` with a pinned real IP.
- The Doppler CLI cannot be pinned, so read secrets via the API instead, using the token the CLI already
  stores: `doppler configure --json` -> `/token`, then
  `curl -6 -H "Authorization: Bearer <token>" https://api.doppler.com/v3/configs/config/secret?project=api_keys&config=dev&name=<KEY>`.
  Never print the value.

## 2Captcha MCP: scope is narrower than the name suggests

`captcha-solve.py` MCP (`mcp_server/server.py`, run with `PYTHONPATH=<repo> .venv/bin/python -m mcp_server.server`;
13 tools) exposes `captcha_solve_recaptcha_v2` plus Selenium click/extract browser tools.
It has NO Turnstile/Cloudflare tool and NO text-input tool, so it cannot:
- clear a Cloudflare Turnstile form (balispaplaces.com) — that wall needs a human browser;
- fill a contact form.
Use it only for reCAPTCHA v2, and check `list_available_workflows` first.

## contactimprov.com (Moti Zemelman) — the highest-value free listing for a CI resource

- Signup: POST `https://www.contactimprov.com/member_edit_profile.html` with email, `new=yes`,
  `password`/`password2`, `new_membership_level=100` (free), `robot=<any 5 digits>`, `show_profile=on`,
  `is_company`, `name`, `country_id=223` (United States), `state=FL`, `city`, `website`, `blurb`, `save=Save`.
  No CSRF token. Success text: "Account created!".
- **The win is the event calendar, not the directory.** POST `member_edit_events.html` with `title`,
  `start_date`/`end_date` (mm/dd/yyyy), `teacher`, `country_id=223`, `state=FL`, `city`, `contact`,
  `description`, `save=Save`. Two of the four Kama Flight hits on the live page came from these posts.
- Verify anonymously at `https://www.contactimprov.com/events.html` (no cookies).
- The public member directory (`members.html`) is regenerated on their side and did not show a brand-new
  member the same day. Do not claim a directory listing from the signup's own success page.
- Rich-format targets here are a real trap: `Contact Improvisation Gold Coast` / `The Farm, Miami 4220` are
  Queensland, Australia, and `miamiimprov.com` is a comedy club. Never list either as Miami.

## ciglobalcalendar.net — account needs admin activation

Registration (Laravel) needs `_token`, name, email, password+confirmation, `country_id`, `accept_terms`, and
an arithmetic field `recaptcha_sum_1` whose addends sit in hidden `random_number_1`/`random_number_2` (plain
math, not a widget — the captcha MCP is irrelevant). It says "successfully registered" and even the password
reset flow completes, but login then 302s back to `/login` and `/events/create` -> `/login`: the account is
inactive until the admin enables it. The manager menu is a Vue SPA, and `POST /events` returns
`401 Unauthenticated` until activation. Admin: Eckhard Mueller <mullecki@web.de>. Registration mail reaches
`hello@miamicontactimprov.com` -> forwards into Max's Gmail, so the mailbox is readable via `gws`.

## bali.business — admin-gated after registration

Listeo/WordPress: `POST /wp-login.php?action=register` with `register_security`, `_wp_http_referer=/en/add-listing/`,
`user_role=seller`, email, `first_name`, `last_name`, `privacy_policy`, `terms_and_conditions` (both `on`).
Password is generated server-side and emailed; a 4-digit `listeo_otp[token][code_N]` step follows. After
registering with the brand identity the account reported "Your account is not enabled for selling, please
contact the administrator" and no code mail arrived — it needs their admin, not another attempt.

## Reading a brand-domain inbox

Resend receiving works for a verified domain: `curl -6 -H "Authorization: Bearer <RESEND_API_KEY>"
https://api.resend.com/emails/receiving?limit=25` lists inbound mail (id, from, subject, created_at), and the
body is fetchable per message id. This is how OTPs/verification mail for an anonymous brand are read without
exposing a personal mailbox.

## Business identity on every send (see references/business-email-identity.md)

`miamicontactimprov.com` is now verified in Resend for sending (2026-09-14: `resend._domainkey` TXT,
`send` MX/TXT, `rsend` CNAME; root MX left on Cloudflare Email Routing so forwarding survived). Send
business mail from the business address with `reply_to` on the same address and no personal Cc - a personal
Gmail as the authenticated sender rewrites `From:` and exposes the address no matter what the header says.
