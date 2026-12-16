# Giving a brand domain a real mailbox

A domain can send transactional mail (verified sending domain, DKIM/SPF present) and still be unable to RECEIVE anything, because receiving needs an MX record at the apex and nothing creates one by default. That gap is invisible until a directory asks for a verification reply and the listing silently never appears.

Two viable architectures. Pick by which credential you hold. They are mutually exclusive on the apex MX, because one name carries one MX.

| Path | Inbound lands in | How it is read | Needs |
|---|---|---|---|
| Resend receiving | the Resend API | your tooling or a cron poll | a Resend key, `capabilities.receiving` |
| Cloudflare Email Routing | an existing inbox (Gmail) | a normal inbox, replies work natively | the zone's **global** API key |

Path B is the better end state when the mailbox is meant to be answered by a human, because a reply works natively. Path A is better when no global key is available.

**A third option sits on top of Path A and does NOT move the apex MX.** Keep Resend receiving exactly as-is and have a job re-send each inbound message to an inbox Max actually opens (`POST /emails` with `from` = the brand address). That preserves both the API reader and the scheduled watcher, whereas Path B kills both — so when the complaint is "the mail is not reaching me", offer the forward-from-API path first and only propose Path B if the answer must be typed inside the destination inbox.

## Check for the MX first

No apex MX = no inbox, whatever the sending setup looks like.

```bash
dig +short MX <domain> @1.1.1.1;  dig +short MX <domain> @8.8.8.8
```

## Path A — Resend receiving (no new credential when the domain already sends via Resend)

```bash
# 1. turn receiving on for the domain (get its id from GET /domains)
curl -s -X PATCH https://api.resend.com/domains/<domain_id> \
  -H "Authorization: Bearer $RESEND_API_KEY" -H "Content-Type: application/json" \
  -d '{"capabilities":{"receiving":"enabled"}}'
# 2. re-read GET /domains/<domain_id> — it now lists a `Receiving MX` record
```

3. Create that MX record wherever the zone's DNS lives and wait for its status to flip
   `pending` → `verified`. The domain row reads `partially_verified` in between — that is the
   pending MX, not a broken setup.

```bash
curl -s -X POST "https://api.cloudflare.com/client/v4/zones/<zone_id>/dns_records" \
  -H "Authorization: Bearer $CF_DNS_TOKEN" -H "Content-Type: application/json" \
  -d '{"type":"MX","name":"<domain>","content":"inbound-smtp.us-east-1.amazonaws.com","priority":10,"ttl":1}'
```

4a. **Prove the loop.** On THIS path a self-addressed send is valid proof, because you read the
   message back out of the provider's API and no forwarding step is involved:

```bash
curl -s -X POST https://api.resend.com/emails -H "Authorization: Bearer $RESEND_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"from":"Brand <hello@<domain>>","to":["hello@<domain>"],"subject":"inbound test","text":"inbound test"}'
# then, after ~30-60s:
curl -s "https://api.resend.com/emails/receiving" -H "Authorization: Bearer $RESEND_API_KEY"
```

`GET /emails/receiving` returning the message is the proof. `last_event: delivered` on the
outbound row is not — it already read `delivered` while inbound was still broken.

## Reading the inbox on Path A (and why "I didn't get an email" is a forwarding statement)

On this path the brand address has **no mailbox behind it at all**. Inbound lands in Resend's
receiving API and stays there. So "I didn't get an email" is almost never a delivery problem —
the message is sitting in the API unread, and the answer is to read it, not to re-send anything
or go hunting in a Gmail mailbox. Confirm the architecture first, then read:

```bash
dig +short MX <domain>          # inbound-smtp.us-east-1.amazonaws.com == Resend receiving
python3 ~/.hermes/scripts/brand_inbox.py              # newest 25, every brand domain
python3 ~/.hermes/scripts/brand_inbox.py --action     # only ACTION-word subjects
python3 ~/.hermes/scripts/brand_inbox.py --new        # only unseen since the baseline
python3 ~/.hermes/scripts/brand_inbox.py --read <id>  # one full message body
```

The scheduled watcher is a **notifier, not an inbox browser**. It dedupes against `seen.json`,
so it returns nothing when there is no NEW mail — correct for a cron, useless for "where is my
email". Never read its silence as an empty inbox: run the reader and quote what is there. Two
more traps on the same theme: the baseline run suppresses a digest entirely, so mail that arrived
before the watcher existed is never announced; and `--action` matches the SUBJECT only, so a real
action item can hide behind a bland subject — `--read <id>` before dismissing anything.

A reader script in `scripts/` (`scripts/brand_inbox.py`) is the reusable copy; the one in
`~/.hermes/scripts/` is the live install, kept beside `business_inbox_watch.py` because that
module owns the key resolution and the `DOMAINS` list. Add a brand by appending to `DOMAINS`
there — do not fork a second copy of the key resolution.

## Getting that mail into a real mailbox WITHOUT moving the MX

Reading answers "what is in there"; it does not put anything in front of Max. When the ask is
"forward it to me", do NOT switch the apex MX to Path B — that buys native forwarding but kills
Resend receiving, and with it the reader, the watcher, and the API trail. Keep the API path and
forward from it:

```bash
python3 ~/.hermes/scripts/brand_inbox_forward.py   # forward every unseen message, and prove each one
```

- Sends through Resend from the brand address: a banner, then original From/To/Date/Subject, then the
  full body.
- **`Reply-To` is set to the original sender**, so answering from Gmail actually reaches them — and
  that reply carries Max's personal address. That breaks the Tantra anonymity invariant, so state it
  rather than letting him find out: for any customer-facing brand contact, generate the reply through
  the brand sender instead of replying from the personal mailbox.
- **Skips our own noise** — senders `hello@<brand>`, `hello@maxpetrusenko.com`, and subjects matching
  test / inbound-verify / delivery-proof patterns. Without that filter it re-forwards tooling chatter
  on every tick and the signal disappears.
- Dedupes on `~/.hermes/state/business-inbox/forwarded.json`, deliberately a DIFFERENT file from the
  watcher's `seen.json`: "announced to Max" and "copied into a mailbox he reads" are different facts,
  and sharing one file makes one path silently suppress the other.
- **Proves each forward** by polling `GET /emails/<id>` until `last_event` leaves `sent`/`queued`
  (`delivered` / `bounced` / `complained`). A 200 from the send endpoint is the outbound half only —
  the same trap this reference already documents for Path B.
- Scheduled as cron `brand-inbox-forward`, every 15m, `no_agent`, `deliver=local` (the forwarded mail
  IS the notification) with failures routed to Telegram. Empty stdout delivers nothing.

### Handing the mail to Gmail is not the same as Max seeing it

`last_event: delivered` means Gmail's MX accepted the message. It says nothing about which tab it
lands in, and Gmail classifies these forwards into `CATEGORY_FORUMS` — the **Forums tab**, where a
forward nobody clicks is indistinguishable from one that never arrived. Three findings from
closing that gap, all measured rather than assumed:

- **The forwarder files its own mail.** After a proven deliver it matches the Gmail copy by the
  RFC822 Message-ID Resend returns and applies `CATEGORY_PERSONAL` + `IMPORTANT` + a `Brand Inbox`
  label, stripping `CATEGORY_FORUMS`/`CATEGORY_UPDATES`. Adding `CATEGORY_PERSONAL` really does put
  the message in Primary — verified by re-reading `labelIds` after the modify.
- **Gmail filters are not an option with this token** (`403 insufficientPermissions`):
  `gmail.settings.basic` is not granted while `gmail.modify` and `gmail.labels` are. Do not plan a
  filter-based fix; `messages.modify` is the lever that exists. Retro-filing an already-delivered
  batch is a loop of `messages.modify` over the ids.
- **Match on `rfc822msgid:`, never on the subject.** A subject search also hits the ORIGINAL message
  (its subject lacks only our `[brand]` prefix) and, for self-addressed smoke tests, the SENT copy —
  so a subject match is ambiguous exactly when it matters. The Message-ID is unique per forward.
  And it is NOT in the send response (`POST /emails` returns only `{"id": ...}`): read it back from
  `GET /emails/<id>`, which the delivered-proof poll is already fetching.
- **Filing lags the send by roughly a minute**, so make it a second phase with a pending list retried
  on the next tick, not a sleep-and-retry inside the send loop. A message Gmail has not indexed yet
  simply stays pending; the next tick files it and the run stays silent either way. Warn when
  something has been pending for over an hour — a row stuck only in the Forums tab must not read as
  success.

## Path B — Cloudflare Email Routing (forwards the brand address into an inbox already read)

**Reachable with `api_keys/prd:CLOUDFLARE_API_KEY_GLOBAL`** via `X-Auth-Email` / `X-Auth-Key`.
Scope is the variable here, not the capability: per-account and user-scoped tokens answer
`Authentication error [code: 10000]` on `/zones/<id>/email/routing*` while writing DNS on the
same zone fine, and wrangler's stored OAuth is bound to a different account. Reach for the
global key and the routes work — do not conclude the capability is unavailable.

```bash
ZONE=<zone_id>; KEY=$CLOUDFLARE_API_KEY_GLOBAL; EMAIL=<account email>
# 1. enable — this is what publishes route1/2/3.mx.cloudflare.net. Do NOT hand-create MX records.
curl -s -X POST -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY" \
  "https://api.cloudflare.com/client/v4/zones/$ZONE/email/routing/enable"
# 2. settings — want enabled:true, synced:true, status:"ready"
curl -s -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY" \
  "https://api.cloudflare.com/client/v4/zones/$ZONE/email/routing"
# 3. destination — read `verified`, not merely present; it may already be verified by another zone
curl -s -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY" \
  "https://api.cloudflare.com/client/v4/accounts/$ACCT/email/routing/addresses"
# 4. rules — one literal address rule plus a catch-all, both enabled
curl -s -X POST -H "X-Auth-Email: $EMAIL" -H "X-Auth-Key: $KEY" -H "Content-Type: application/json" \
  "https://api.cloudflare.com/client/v4/zones/$ZONE/email/routing/rules" \
  -d '{"name":"hello","enabled":true,"matchers":[{"type":"literal","field":"to","value":"hello@<domain>"}],"actions":[{"type":"forward","value":["<inbox>"]}]}'
```

Destination verification is per-ADDRESS, not per-zone: an address already `verified` from a
prior zone needs no new click, so check that field before asking Max to do anything.

4b. **Proving this path is where self-addressed tests fail — read this before concluding anything.**
   Never test a forward by sending from the destination inbox, or from the forwarded domain to
   itself. Cloudflare suppresses that as a loop, silently from the sending side. What you get
   instead is a Cloudflare notification reading *"Missing email from X to Y?"*, which proves the
   routing pipeline MATCHED the pair and dropped it — not that the forward works. A same-domain
   or same-address test therefore cannot distinguish a working forward from a broken one, and
   `last_event: delivered` on the send only means the MX accepted it.

   Use a genuinely external sender. When the only senders available are the destination address
   and the domain itself, that is not a proof — report the mailbox as CONFIGURED-BUT-UNPROVEN,
   state the exact evidence you do have (MX live, `status:"ready"`, destination `verified`, rules
   enabled), and name the one-line test Max can run from any other address. Never dress the
   configuration up as "the mailbox works".

## Adding an outbound identity without breaking inbound

A domain can run Cloudflare routing inbound AND Resend outbound at once, provided Resend
receiving stays DISABLED (`capabilities.receiving: "disabled"`). Resend then publishes only
DKIM/SPF/CNAME names — `send.`, `rsend.`, `resend._domainkey` — and leaves the apex MX alone, so
inbound routing survives. No SPF merge is needed on that layout because the Resend SPF sits on
`send.`, not the apex. After verifying the records, re-read the apex MX to confirm it is still
the routing host.

## Constraints to state plainly instead of planning around

- **Never ask for, type, or store a dashboard password**, and never satisfy a verification step
  with Max's personal address.
- Whatever a directory sends to the brand address — verification links, listing confirmations,
  reply requests — lands wherever that path delivers, so a scheduled check (or a notification
  job) is what turns it into an actionable message rather than an unread inbox.

  **That check now exists — reuse it, do not rebuild it.** `~/.hermes/scripts/business_inbox_watch.py`
  polls `GET /emails/receiving` for every brand domain, dedupes against
  `~/.hermes/state/business-inbox/seen.json`, flags messages matching ACTION words (verify, confirm,
  activate, reset, approval, listing, reply), and is scheduled as the cron job `business-inbox-watch`
  (every 30m, `no_agent`, delivered to Telegram). Watchdog semantics matter here: empty stdout sends
  nothing, so it stays quiet when there is no mail — but it prints a warning when the inbox cannot be
  read at all, because silence must never be mistaken for all-clear. Add a new brand domain by
  appending it to `DOMAINS` in that script.
  Its key resolution deliberately avoids the Doppler CLI (which fails on this host when the router
  hijacks TLS to api.doppler.com) by reading the CLI's stored token locally and calling the API;
  env var and `.env.local` fallbacks come after.

  It **only reports mail it has not seen before**, so pair it with `scripts/brand_inbox.py` for
  any question about what is in the inbox right now (see "Reading the inbox on Path A" above).
  The watcher tells Max when something new arrives; the reader answers what is sitting there.
- Do not put the brand address in the `Reply-To` of outreach mail until the receiving path is
  proven against an external sender. Otherwise a broken forward eats the target's reply and it
  reads to Max as the target ignoring him.
