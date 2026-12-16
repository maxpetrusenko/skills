---
name: customer-support-ops
description: "Use when verifying support channels and self-serve cancels."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [support, customer-facing, deliverability, self-serve, subscriptions, cron-coverage, verification]
    related_skills: [domain-operations, email-inbox-triage, public-web-property-ops]
---

# Customer Support Operations (Max's products)

## Overview

Use for the class of task where a customer (or Max) says customers can't reach support, can't cancel or
never got a reply — or Max asks "can they cancel on the website?", "do we have a support button?", "is
there an agent that fixes issues coming from the website?".

The governing idea: **a support channel is only real if a message sent through it reaches a human and
a reply can get back out.** Verify every published entry point, prove delivery with a provider event,
and answer the agent-coverage question from the job/script inventory instead of from optimism.

## Standard workflow

### 1. Inbound deliverability first

If mail to a published address bounces or "disappeared", fix the pipe before reading application code:
no apex MX = every `@apex` address is undeliverable while the site's own contact form keeps working,
which makes the address look fine. Diagnosis + fix recipe (Cloudflare Email Routing, Mailgun routes,
SPF merge, delivery proof, and the outbound reply path): `domain-operations` →
`references/cloudflare-email-routing-inbound-repair.md`.

### 2. Inventory every entry point, then classify each as delivered or dead

```bash
rg -n 'support@|mailto:' --glob '!node_modules' --glob '!*.map' --glob '!**/.next/**' .
rg -n 'SupportModal|/support|Contact Support|Support' src components netlify/functions
```

Surfaces that get forgotten: FAQ and troubleshooting pages, Terms/Privacy/refund copy, password-reset
and purchase-confirmation templates, in-product links (browser-extension popup, error states), and the
app-store listing. A `mailto:` in a password-reset mail is a promise to a user who is already locked
out — treat each one as a claim to verify, not decoration.

### 3. Prove the form end to end (do not infer it from the handler)

Find the real function path in `netlify.toml` redirects, POST it with a real body, assert the response,
then confirm both mails moved: the admin notification and the customer acknowledgement. A 200 with
`{"success":true}` plus an arriving notification is the proof.

### 4. Verify each self-serve paid action

- Read the deployed handler: the auth gate, the single provider call (cancel-at-period-end, cancel-now,
  reactivate), and what state it writes.
- Provider-side truth, never UI copy: for Stripe, `GET /v1/subscriptions?status=all&limit=100` +
  `GET /v1/customers` → `status`, `cancel_at_period_end`, `canceled_at`. Historic cancellations prove
  the path is reachable in production; no pending `cancel_at_period_end` only means nobody is
  mid-cycle right now.
- **Lockout check (the crux).** Diff the provider's payer emails against the app's auth users
  (Supabase service key: `GET /auth/v1/admin/users?per_page=1000`). If every payer owns an account,
  self-service is reachable and "people are unable to cancel" is a *support-reachability* problem
  (bounced address, invisible button, dead reply route) — say that instead of hunting a product bug.
- Storage caveat: state may be written to a schema-free store (Netlify Blobs doc / JSON blob) rather
  than the SQL table with a similar name. A column missing from the table is NOT proof the write
  fails — read the storage helper the handler actually calls before reporting a bug.
- Check whether a billing portal exists before assuming the dashboard is the only door: grep for
  `billingPortal|billing portal|customer portal`. If it is absent, the in-app cancel button is the
  only self-serve path and it must be reachable and visible.

### 5. Agent / automation coverage — answer from the inventory

```bash
python3 - <<'PY'
import json, pathlib
jobs = json.loads(pathlib.Path('~/.hermes/cron/jobs.json').expanduser().read_text())['jobs']
for j in jobs:
    print(j.get('name'), '| deliver=', j.get('deliver'), '| enabled=', j.get('enabled'),
          '| script_only=', j.get('no_agent'))
PY
```

- The file is `{"jobs": [...], "updated_at": ...}` — unwrap `['jobs']`. Iterating the top-level dict
  yields key strings and makes the whole job list look absent, i.e. produces a false "nothing handles
  this" answer.
- Script-only jobs (`no_agent: true`) hold their real purpose in `prompt`; that text names the
  mailboxes/domains they read, which is the fastest way to learn coverage.
- Cross-check the scripts they call (`~/.hermes/scripts/*inbox*.py`) for their domain lists: a brand
  can be missing from a watcher with a generic name. `deliver: local` means nobody is notified;
  `deliver: telegram:<chat_id>` reaches Max's phone.

### 6. Reply from the brand address, with proof

Use the sending shape the domain actually supports (`From: <Brand> Support <support@mg.<domain>>` +
`Reply-To: support@<apex>`), then report the provider event you saw (see the "Outbound" section of the
reference above).

- **Send in the existing thread.** Read the customer's ids (`gws gmail users messages get --params
  '{"userId":"me","id":"<id>","format":"metadata","metadataHeaders":["Message-ID","References"]}'`) and set
  `h:In-Reply-To` to their `Message-ID` plus `h:References` to their parent first, then theirs. Without
  both, the reply forks a second thread and the customer sees brand-new mail.
- **Verify with the events endpoint, never the queue response.** `GET /v3/<domain>/events?message-id=<id>`
  must show `accepted` then `delivered` with `code 250`, `tls`, `certificate-verified`. A send returning
  `200 {"id":...,"message":"Queued."}` is only accepted — say which one you actually have.
- **A domain-scoped sending key returns HTTP 401 on `/events`** while sending fine. Use the account-level
  private key for the verification read; a `mailer-daemon` bounce in the inbox is the second signal.
- **A customer's bug report describes the RELEASED build, not your HEAD.** Establish which published
  version they run before touching code — see `browser-extension-release-ops`.

### 7. Close the loop on the product surface

If a customer-facing template still points at an address that is merely routed (a sending subdomain),
change it to the published address. That is a code edit plus a deploy — flag it as an open item rather
than silently leaving a confusing address in customer mail.

## Reporting rules (Max)

- Per item: yes/no plus the evidence (which entry point is live, what landed where, what the provider
  shows). No "should work".
- Never call it a ticket system unless there is a queue/status. "Each submission is one email thread;
  no queue, no SLA clock" is the honest shape and it names the gap Max wants closed.
- Recommending or building a watcher/responder is a new workflow: it needs the AGENTS.md Phase 0
  artifact before implementation. Offer the safe first shape — triage digest + drafted reply to
  Telegram, human sends — before proposing auto-replies to customers.
- Separate what you actually sent/changed in production from what is still proposed, and say who
  received the send.

## Pitfalls

- Answering "customers can't cancel" from product code alone; a dead published address blocks the
  human path long before the product does.
- Declaring a form works because the handler returns success, without checking that the notification
  and the acknowledgement both landed.
- Believing an inbound-only fix creates a sender (see step 6).
- Trusting a job/script name for coverage instead of reading its domain list.
- Leaving a dead `mailto:` in a customer template because the address now forwards anyway.
- Echoing secrets while pulling deployed env (`netlify env:list --json` → temp file, mode 600; read
  values programmatically, never into the transcript).

## Verification checklist

- [ ] Inbound path proven by a delivered event, not by DNS presence.
- [ ] Every published support entry point listed with live/dead status.
- [ ] Form POST tested against the deployed endpoint.
- [ ] Self-serve action checked on the provider side and against the app's auth users.
- [ ] Agent coverage stated from the cron/script inventory (unwrapped `['jobs']`).
- [ ] Reply sent from the brand address with the provider's delivery event as proof.
