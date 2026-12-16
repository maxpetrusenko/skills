# Provider Integration Health Probes

Recipes for answering "is this integration really working?" and "do we have credits?" without printing a secret. Everything here is read-only, or sends exactly one clearly-labelled test artifact to the account owner's own address. Never create a charge.

## 0. Prod vs local credential fingerprint (no value ever printed)

The single highest-value first probe: the same variable name in prod and local can hold different accounts, so a local "out of credits"/"unauthorized" reading proves nothing about prod.

```bash
# hash the local value
grep -E '^OPENAI_API_KEY=' .env | cut -d= -f2- | tr -d '"\'\n' | shasum -a 256 | cut -c1-16
# hash the prod value straight out of the platform CLI
netlify env:get OPENAI_API_KEY | tr -d '\n' | shasum -a 256 | cut -c1-16
```

Same prefix -> same credential, so local failures are prod failures. Different prefix -> the environments are separate; verify each one on its own. Any CLI that prints the value to stdout works (`netlify env:get`, `coolify app env --show-sensitive`, `docker exec <c> printenv` piped into `shasum`). Loop it per key and print only `key local=<hash8> prod=<hash8> -> same|DIFFERENT`.

## 1. Is a key funded, or merely valid?

- `GET https://api.openai.com/v1/models` returning `200` proves **authentication only**. A key with zero balance answers 200 here and still cannot generate anything.
- Credit/usage endpoints do **not** work with a normal secret key: `GET /v1/dashboard/billing/credit_grants` returns `403` ("must be made with a session key"), and `GET /v1/organization/costs` needs an **admin** key. Do not report a balance you could not read.
- The decisive probe is one minimal paid call — the same model the app uses:

```bash
curl -s -o /tmp/oai.json -w 'HTTP:%{http_code}\n' https://api.openai.com/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"say OK"}],"max_tokens":5}'
```

  - `200` -> key is live and funded; report usability, not dollars.
  - `429` + `"type":"insufficient_quota"` + `"code":"credit_balance_exhausted"` -> valid key, **zero credits**. Report exactly that.
- Read the app's error handling before drawing conclusions: a `catch` on provider `429`/`5xx` that returns a deterministic fallback means a dead key still produces rows marked `success`. Only artifact content (or a fallback marker string in the output) distinguishes them.

## 2. Mailgun: prove deliverability and volume separately

```bash
# domain state
curl -s -u "api:$MAILGUN_KEY" "https://api.mailgun.net/v3/domains/$DOMAIN"        # state=active, is_disabled=false
# one labelled test to the owner's own address
curl -s -u "api:$MAILGUN_KEY" "https://api.mailgun.net/v3/$DOMAIN/messages" \
  --data-urlencode "from=App <noreply@$DOMAIN>" --data-urlencode "to=$OWNER_EMAIL" \
  --data-urlencode "subject=Mailgun delivery test" --data-urlencode "text=verification"
```

- `200 {"id":"<...@domain>","message":"Queued. Thank you."}` is only *queued*. The proof is in the events feed: `GET /v3/$DOMAIN/events?limit=10` -> `accepted` then `delivered`, with `delivery-status.message` like `250 2.0.0 OK ... gsmtp`.
- Volume/recency: `GET /v3/$DOMAIN/stats/total?event=accepted&event=delivered&event=failed&duration=30d`. All zeros means the product has not emailed anyone in a month — a strong, checkable claim.
- `GET /v3/domains?limit=50` lists every domain on the key with `state`, `is_disabled`, `type` (custom vs sandbox). A sandbox domain only mails authorized recipients, which silently breaks reports.
- If local and prod share the key, a local test send hits the live account — fine for a labelled test to the owner, and never to a customer list.

## 3. Stripe: did the paid path ever actually complete?

- Charge metadata propagates from `payment_intent_data.metadata`, so `GET /v1/charges?limit=10` gives you `<charge_id, amount, billing_details.email, metadata.<app-id>>`. Enumerating charges is the reliable "has anyone paid?" probe because the events API prunes.
- **An empty `GET /v1/events?types[]=checkout.session.completed` list is NOT evidence nothing happened** — Stripe events expire (~30 days). Cross-check old sessions/charges instead.
- `GET /v1/webhook_endpoints?limit=10` -> `url`, `status`, `enabled_events`. A handler that only ever receives `charge.succeeded` cannot be debugging a `checkout.session.completed` branch it may not have.
- Close the loop in the app DB: fetch the `report_id` from the charge metadata and read the row's `payment_status`, `webhook_result`, `email_result`. `paid` + `success` + `email_result=true` on a historical row is the only acceptable "the paid email path works" evidence. A row left `free` after a successful charge is a real inconsistency worth reporting.

## 4. Use the app's state store as the async observable

When the browser (not your curl) triggers the worker, the HTTP response tells you nothing. Poll the row:

```python
# Supabase REST, service/anon key — read the status column until terminal
f"{SUPABASE_URL}/rest/v1/{TABLE}?report_id=eq.{rid}&select=result,<artifact_col>"
```

Print `t+Ns result=<state> artifact_len=<n>` each poll so progress survives a timeout. `processing` -> `success` with a non-trivial artifact length is the proof; a row stuck at `processing` after the worker returned a 502 means the function was killed mid-flight (see the Netlify timeout note in SKILL.md), not that the provider failed.

## 5. Reporting shape

Lead with the verdict, then the probes you actually ran (with the returned status codes), then the gaps found while probing. Separate "works" from "works in prod, but the local key is dead" and from "wired but unexercised since <historical record>". Never present a wired-but-never-fired path as verified.
