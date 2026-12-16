---
name: unfollow-x-project
description: Use when working on unfollow-x.com / Mass Unfollow for X.
---

# Mass Unfollow for X (unfollow-x.com)

Max's Chrome extension + marketing site + dashboard. Support inbox is
support@unfollow-x.com, which forwards to the main Gmail (query it with `gws`).

## Repos and hosts

- Local checkout: `~/Desktop/Projects/mass-unfollow-extension` (often dirty on a
  release branch - check `git status` before trusting it, prefer a fresh worktree
  off `origin/main` for fixes).
- Remote: `appDevelopment-tech/x-unfollow-assistant`.
- Site: `mass-unfollow-website/` (Next static export), prod = Netlify project
  `unfollow-x`, auto-deploys **on merge to main** - merging is shipping.
- Functions: `mass-unfollow-website/netlify/functions/*` (Netlify Blobs for
  license storage, store `licenses`, key `data`, a single JSON doc with a
  `licenses` array).
- CI: self-hosted runner labeled `[self-hosted, unfollow-x]` (no GH minutes);
  hosted runners are billing-blocked for this account.

## CLI quirks on Max's Mac

Every network CLI needs the proxy unset; Google/Netlify also need the system CA:

```bash
env -u HTTP_PROXY -u HTTPS_PROXY SSL_CERT_FILE=/etc/ssl/cert.pem gws gmail users messages list --params '{"userId":"me","q":"..."}'
env -u HTTP_PROXY -u HTTPS_PROXY NODE_EXTRA_CA_CERTS=/etc/ssl/cert.pem netlify status
```

- `gws` needs `"userId":"me"` in `--params` or it silently returns nothing, and
  with the wrong CA it returns a 401 "invalid peer certificate: UnknownIssuer"
  (looks like an auth failure, is not one).
- netlify CLI: `netlify blobs:get licenses data > file.json` is the read-only way
  to inspect prod license/subscription rows. Never print the whole blob (PII:
  emails, license keys) - extract the fields you need.
- `.env` / `.netlify/state.json` reads are blocked by the secret guard. You do
  not need them: the test harness stubs every network dependency.

## Test lane

```bash
npm ci && npm ci --prefix mass-unfollow-website
env -u HTTP_PROXY -u HTTPS_PROXY npx playwright test tests/e2e/x.spec.ts --reporter=list
```

- Specs live in `tests/api` (node-side, often with `require.cache` module stubs
  for Stripe/Blobs) and `tests/e2e` (browser). `playwright.config.ts` boots
  `next dev` for e2e; `PLAYWRIGHT_SKIP_WEBSERVER=1` + api-only specs for speed.
- Flow for any customer-visible defect: reproduce RED first (a spec that fails on
  the current code), prove it fails on the pre-fix code and passes after, then
  gate it in a workflow. `git show HEAD:path > path` is the quick way to run a
  spec against the pre-fix file.
- Dashboard/login specs: `page.getByLabel('Email address')` is ambiguous (the
  sitewide newsletter form has the same label) - scope to the form / `input#email`.
- Retention modal on cancel is headed "Wait! Don't leave yet" and the decline
  button is "No thanks, proceed to cancel".

## Business rules learned the hard way

- A paying customer must always have a self-serve cancel path: the dashboard
  asks `manage-subscription` for billing for every signed-in account (never
  gate it on license fields - `get-user-licenses` does not return
  `stripe_subscription_id`), and Stripe is the source of truth for whether a
  subscription exists, not a cached license `status`.
- Check what a customer actually sees before believing the UI copy: `curl` the
  prod page, pull the `/_next/static/chunks/*.js` it references and grep the
  literal strings. That is how "the button exists" claims get settled in seconds.

## Support triage

1. Find the thread with `gws` (search the customer's email), read the full
   thread, and check `to:<customer>` to see whether Max already replied.
2. Ground the claim in prod data (Blobs license row) + the shipped bundle before
   answering.
3. Draft in Max's voice (lowercase, no dashes).

### Sending the reply as support@unfollow-x.com

Max's replies go out through **Mailgun**, not Gmail (that is why they never show
up in a Gmail sent folder and why `to:<customer>` finds nothing):

- No Gmail account here has a `support@unfollow-x.com` send-as alias (`gws`/
  `gog` `settings sendas list` show only the account's own address), and Resend
  does not have unfollow-x.com as a verified domain, so neither can send as it.
- Mailgun sending domain is `mg.unfollow-x.com` (in Netlify env, context
  production). Send as `Mass Unfollow Support <support@unfollow-x.com>` - the
  domain is authorized and that is the exact From on the thread's earlier
  replies.
- Read the key without echoing it: `netlify env:list --plain --context production`
  (values inline; `netlify env:get <NAME>` intermittently answers "No value set
  in the dev context", so do not rely on it). Keep the value inside one script,
  never in argv or output.
- Thread the reply or the customer gets a new email: copy the original
  `Message-ID` into `h:In-Reply-To` and append it to the existing `h:References`
  chain (fetch both from the Gmail message headers).
- Verify delivery for real: `GET /v3/<domain>/events` must show `accepted` **and**
  `delivered` for the recipient before you report the reply as sent.

Python `urllib` needs `ssl._create_unverified_context()` for api.mailgun.net on
this host (self-signed cert in the chain), and curl needs `--cacert
/etc/ssl/cert.pem`.
