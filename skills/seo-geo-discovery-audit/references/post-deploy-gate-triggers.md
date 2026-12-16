# Post-deploy triggers for an SEO / structured-data gate

A gate's value is proportional to how soon after a deploy it runs, and a gate that never learns a deploy
finished is a cron pretending to be CI. This file covers the trigger matrix, the receiver endpoint, what a
deploy actually ships, and the evidence chain from commit to crawler.

## How can a gate learn a deploy finished?

| Host | Outbound "deploy finished" callback | Use instead |
| --- | --- | --- |
| Netlify | yes — outgoing webhook notification, event `deploy_succeeded` (`POST /api/v1/hooks?site_id=<id>` with `{type:"url", event:"deploy_succeeded", data:{url}}`) | the webhook: it fires AFTER the site is public, which is the ordering a post-deploy gate needs |
| Cloudflare Pages | no — the API only has INBOUND deploy hooks (they start a build) | a fingerprint-polling timer; do not add the call to the publish workflow just to shave minutes |
| Coolify | no outbound deploy webhook | the app's **post-deployment command** (`PATCH /api/v1/applications/{uuid}`, then read it back; end with `; true` so a notifier can never fail a deploy; chain `curl \|\| wget \|\| node` because slim images lack curl) |
| Vercel / other | deploy hooks are inbound | assume the polling fallback until proven otherwise |

- **Read back every wiring you create.** GET the hooks list, GET the app record: a 201 from the create
  call is not proof the platform will call you.
- Filter notification records by `event` AND a non-null target URL. Platforms pre-create default
  notifications (deploy_failed, deploy_locked) that are disabled or point nowhere; counting them as
  "wired" inflates the report.
- **Site-keyed events fire per SOURCE, not per host.** One app record can serve several hostnames (Coolify's
  `fqdn` field is a comma-separated list), so a single deploy announcement must fan out to every host that
  app serves — otherwise the multi-brand deployment is gated for one brand only.
- A timer is the honest fallback, not a defeat: it needs to detect a CHANGED fingerprint (sitemap body hash
  / newest lastmod), not to re-run the whole gate every tick, or it rewrites submission timestamps for
  unchanged sites forever.

## The receiver

- Small authenticated HTTP listener on the always-on host (systemd unit/socket), shared-secret token in a
  0600 file OUTSIDE any repo.
- Contract: `POST|GET /hook/<domain>?token=…` (accept the token in a header too) → `202` +
  `systemctl start --no-block <gate>@<domain>.service`; leave `/healthz` unauthenticated so monitoring
  needs no secret.
- Guards, each proven with curl: missing token 403, wrong token 403, unknown domain 404, immediate repeat
  429 (per-domain cooldown + per-IP rate limit), oversized body 413, wrong verb 501. **Check auth BEFORE
  domain validity** so an unauthenticated probe cannot enumerate the estate.
- Plain HTTP plus a bearer token is acceptable on a private network and is NOT acceptable on the open
  internet — ship TLS or a tunnel with the endpoint, or report it as an explicit handoff.
- Prove the endpoint ran the real chain, not just accepted a request: the per-site gate unit's journal must
  show its steps executing right after the 202.

## What a deploy actually ships

- Read the target app's `build_pack` BEFORE promising that a committed fix goes live. An app pinned to a
  prebuilt image (`dockerimage` + `docker_registry_image_name`/`_tag`) replays that tag: the git commit is
  not in the release, so "deploy queued" is true and irrelevant until a new image is published and the tag
  moved. A `dockerfile`/`nixpacks` app rebuilds from git and does carry the commit.
- Consequence for gates: on an image-pinned app the gate can report and alert, but it cannot cause the fix
  to ship — say that plainly instead of leaving "awaiting deploy" to read as "in progress".

## The evidence chain — each link provable, in this order

1. **Pushed**: confirm the remote has the sha (git ls-remote / log origin/main), never the local tree alone;
2. **Deployed**: the deploy that ran is the one carrying the commit — and on an image-pinned app, the tag;
3. **Gate**: the built artifact passes, AND the negative control — strip the fix, the gate must go red
   (a gate that cannot fail proves nothing about the fix);
4. **Live**: a cache-busted fetch shows the change, per host for a multi-brand deployment;
5. **Submitted**: a sitemap PUT to Search Console returns 204 and `lastSubmitted` moves on read-back; an
   IndexNow ping counts only when its key file is served;
6. **Crawled**: URL Inspection is a SNAPSHOT — a FAIL whose `lastCrawlTime` predates the change is a stale
   reading, not a failed fix. Compare crawl time against deploy time before reporting either verdict.

## Failure alerting that is not decorative

- `OnFailure=` on the per-site unit AND on the timer sweep, delivering through a script that writes a state
  marker, logs to syslog, and pushes to a phone channel.
- **Edge-trigger it**: the dedupe key is site + failed steps + fingerprint, so a red site alerts once and a
  changed failure alerts again instead of the same message every tick.
- **A missing credential must stay VISIBLE**: leave the unit failed (`systemctl --failed`) when no channel is
  configured, rather than swallowing the alert and reporting a healthy system.
- Prove the channel with a real failing run, and treat the before/after as the test: "NOT DELIVERED: no
  working channel" on one run and an HTTP 200 delivery on the next is the negative control for alerting.
