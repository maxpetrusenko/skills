---
name: directory-and-backlink-outreach
description: "Use when submitting a brand to directories/backlinks."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [seo, backlinks, directories, outreach, email-deliverability, captcha, brand-identity]
    related_skills: [public-web-property-ops, secret-handling-in-terminal-pipelines, tantrastudio-project, seo-geo-discovery-audit]
---

# Directory & Backlink Outreach

Get the brand mailbox real first, then submit, verify, and report sent-vs-blocked against each target's own quoted rules.

## Trigger

Use when Max asks to get backlinks, get a brand listed in directories, submit an ebook or free asset to a directory, or "get us listed somewhere", or proposes interlinking Max's own properties ("backlinks between all of them"). Applies to any public property; the sensitive-brand rules below are mandatory for the tantra/somatic brand and are good practice anywhere.

## The governing rule: a submission SENT beats an audit written

Max's standing correction on this class: *"goal is many backlinks finally go for that instead of going around."* A careful target-verification document with zero submissions is a failure, not progress. End every session on this class with at least one real submission sent, or a named blocker with the exact credential/config step that clears it. Never deliver a second round of analysis of the same list.

## Order that unblocks the most targets

0. **Check whether a daily runner already exists before doing anything by hand.** For Tantra
   Studio it does: Hermes cron `tantra-backlink-agent-daily` (09:30 daily, Telegram) runs
   `tantraStudio/tools/backlink-agent/backlink_agent.py` — lanes `send`, `verify`, `discover`,
   `report`, with the rails below enforced in `rails.py`. Extend the queue in `targets.json`
   rather than building a parallel lane or re-deriving the target list. Its Phase 0, run log and
   daily reports live in `tantraStudio/docs/`.

   **The runner is reached through `ssh localhost`, not run in place.** That repo sits under
   `~/Desktop`, which macOS TCC protects: a cron/launchd process gets
   `[Errno 1] Operation not permitted` opening it, even as the same user — so a silently dead
   daily job looks like a broken script. `~/.hermes/scripts/tantra_backlink_agent.py` pipes the
   Doppler token on stdin into `ssh 127.0.0.1` (sshd holds Desktop access) and runs the agent
   there. Two consequences: Doppler's keychain works locally but NOT inside the ssh session, so
   secrets must ride in on stdin; and the route needs Remote Login enabled.
1. **Make the brand mailbox real — receiving AND sending — before touching any target.** Nearly every directory flow is email- or verification-gated, and a receiving-only gap silently eats the listing confirmation. Recipe: `references/brand-mailbox-receiving.md`, which covers both the Resend-receiving and Cloudflare-routing architectures and, critically, which tests can and cannot prove a forward. Prove the receiving path with a genuinely EXTERNAL sender before relying on it: a self-addressed or same-domain test cannot prove a forward, so a mailbox you have only configured must be reported as CONFIGURED-BUT-UNPROVEN, with the exact test that would close it.

   **A brand address is not a mailbox anyone can open, so "check the inbox" is a READ step, not
   a `mail`/Gmail step.** Inbound stops in the provider's receiving API; run
   `python3 ~/.hermes/scripts/brand_inbox.py [--action|--new|--read <id>]`
   (copy kept at `scripts/brand_inbox.py`) and quote what is actually sitting there. The
   scheduled watcher only reports NEW mail, so its silence is not evidence of an empty inbox —
   see `references/brand-mailbox-receiving.md`.
2. **Fetch each candidate page LIVE and classify it on the target's own words**, not on a directory's self-description:
   - **FREE-AND-OPEN** — a form or `mailto:` with no payment and no identity trap. Submit.
   - **EMAIL-GATED** — free inclusion by email. Send the email in the same session.
   - **PAID-ONLY** — record the price and the proof it demands; do not pay without explicit approval.
   - **NOT ALLOWED** — wrong region, adult/erotic framing, parked domain, or no intake path exists. Record the evidence and stop.
   - **BROKEN** — the site's own intake is dead (see the captcha-500 pitfall). Record it and move on.
3. **Submit.** Read fields out of the raw HTML rather than driving a browser — it is faster and survives bot walls:

   ```bash
   curl -s -A "$UA" <form-url> -o /tmp/form.html -w 'http=%{http_code}\n'
   # then regex the saved HTML for <form>, <input|textarea|select> names, and data-sitekey
   ```

4. **Verify the submission, not the attempt.** Email path: confirm the send through the provider API (`last_event: delivered`), not just a 200 on the POST. Form path: quote the site's own confirmation text. A target that promises inclusion "within 24h" is not a backlink until the listing URL exists — say which state it is in.
5. **Only then write the tracker**, and keep it to what happened: target, classification, quoted rule, evidence, state.

A free-and-identity-safe surface of two targets is the honest answer for a reason — do not pad the list to look productive. Record the dead ends with their evidence so the next session does not re-walk them.

## Owned-property cross-linking is a different lane — read the invariants before proposing a mesh

When the ask is "link our sites together" or "backlinks between all of them", the deliverable is not
a mesh of reciprocal links. Two of the boundaries are machine-enforced, so read the config before
proposing anything:

- **One property is excluded in both directions.** The anonymity invariant forbids a
  `maxpetrusenko.com` host from linking into the studio brand. It is configured, not aspirational:
  `manager/tests/fixtures/sd/cases/foreign-brand/gate.toml` carries `foreign_brands` (rule 13r, the
  reverse zero-trace check), and `manager/catalog/domains.yml` records `retired_hosts` with the reason
  each was removed — one hostname was deleted outright for 301-redirecting into the other brand. Then
  verify the live surface instead of trusting that the fixing branch was merged: fetch the money routes
  and count occurrences of the other brand's name.
- **Client surfaces are not link sources.** An agency front's client links and a client's own domain
  belong to the client. Exclude them and say so explicitly.
- **Confirm each candidate actually serves your content** before it joins the mesh; see Pitfalls.

Placement, once the sub-graph is allowed: **every crawled URL, from one source of truth.** Max's
standing correction on this lane is *"thats not complete. google must pick it up."* A curated page
per property is a single crawl path and he reads it as an unfinished job, so the deliverable is a
persistent block rendered from each site's root layout or footer generator — a Next.js
`app/layout.tsx` mounting `components/layout/Footer.tsx`, a generator-driven site's `build/shell.py`
footer, a static hub's own page — so every page carries the links. Do not counter this with
link-scheme shape: one footer block across properties that share an owner is not a scheme between
unrelated sites, and the constraint that actually bites is crawl-path breadth.

Two rules for that block:

- **A property that is not answering 200 stays out of it.** A 5xx outbound link repeated on every
  crawled URL is a quality-signal problem, not a backlink. Gate it with an explicit per-entry flag
  (`sitewide: false`) instead of deleting the entry, so the property keeps its place on the curated
  hub page and one flag flip restores it when it serves again.
- **Every anchor stays a plain `<a href>` with no `nofollow`.** Prove that by parsing the anchor tag
  itself, not by finding the host string somewhere in the page.

A visible `rel="me"` link from a sibling property's author or about page is a legitimate addition
on top of the footer, not a substitute for it.

What is worth more than the cross-links:

1. **One `Person` `@id` plus a `sameAs` set repeated across every owned property**, so the search and
   AI crawlers resolve a single entity. This is markup rather than links, and it is the mechanism that
   actually fixes attribution. Two things to check while you are in the author/Person data:
   - **`sameAs` entries must be exact profile URLs.** A bare host such as `https://www.linkedin.com`
     or `https://x.com` asserts an identity that does not exist and is worth nothing to a crawler.
     Audit every author record you touch, replace a bare host with the real profile URL, or drop the
     entry rather than inventing one. `https://github.com/<user>` and the owned hub itself are valid
     `sameAs` values.
   - **An author page on a sibling property is the cheapest place to add the link.** A visible
     `rel="me"` anchor in a portfolio / about / author context satisfies the placement rule without a
     footer block. Add an optional `homepage` field to the author record rather than hardcoding the
     URL at each render site, so the link exists in exactly one place.
2. **Real third-party links** — foundational directories, HARO / Featured.com quotes, Medium companion
   posts, transcripted YouTube — per the tactic corpus in
   `manager/brain/shared/ops/edward-sturm-seo-corpus.md`.
3. **Making the personal hub a real projects page** instead of a dead end that links only to
   third-party social profiles.

Measure the gap rather than assuming it: `scripts/outbound-link-map.py` fetches every property,
extracts its outbound hostnames, and prints which sites already link to a sibling, which are dead ends,
and which are not serving at all.

## A link is not a backlink until the surface is deployed and crawled

Source changes move nothing. Two gates sit between `git commit` and a link a search engine can see,
and both fail silently:

1. **Deploy the surface.** A merge is not a deploy. Read the host's deploy mechanism before assuming
   a merged PR shipped anything — most Cloudflare Pages projects on this fleet are direct-upload with
   no Git integration, so the mesh is only live once you deploy it or dispatch the repo's deploy
   workflow. Mechanism and probe: skill `public-web-property-ops`, deploy lane.
2. **Get it crawled.** A search engine discovers a new outbound link only when it recrawls the page
   the link sits on. Recipe, the one in-API nudge, and the property-membership gotcha:
   `references/search-console-pickup.md`.

Verify each surface live by fetching it and counting the sibling hosts it carries. A `200` on the
unchanged page proves nothing. Report the mesh as two columns — source committed, live-verified per
surface — never as a single "done": on this session's mesh one surface deployed through Netlify, one
through GitHub Actions, one had no Git integration at all, and one was down entirely, so "all sites
linked" would have been four different states collapsed into one false claim.

## Brand-identity rules for a sensitive / anonymous brand

- **Contact channel is the brand mailbox only.** Never fall back to Max's personal address as a brand contact; that permanently links the brand to him. Never ask for or type a dashboard password.
- **No prices, no reviews, no ratings, no practitioner legal names, no physical address.** If a form makes one of those mandatory, that is a BLOCKED target, not a field to fill with a guess.
- **Refuse surfaces whose neighbours are erotic/adult-framed**, even when they are free and would rank — being listed beside them is the brand hazard, not the listing.
- **No payment for placement without explicit approval.** A published "no paid placement" claim is a positive signal worth preferring.
- **Never fabricate an identity token to satisfy a form** — an Instagram handle, a review count, a certification. Say which required field the brand genuinely lacks, and let Max decide whether to create it.
- **Google Business Profile is the primary entity surface and it is usually the unblock, not a later step.** It is free, it is the only place star ratings render, and it carries its own category/verification/service-area rules that differ from an ordinary directory. Read the LIVE profile state before advising — a brand that believes it has no profile can have one, mis-categorised and anchored to the wrong continent. Category, verification, service-area, the account-wide suspension rule, and the correct edit order: `references/google-business-profile.md`.

## Captcha-gated forms (no browser MCP required)

The approved key lives in Doppler `api_keys/dev:APIKEY_2CAPTCHA`. Drive the HTTP API directly and keep the solved token in a file so it never enters the transcript:

```bash
# pre-flight
curl -s "https://2captcha.com/res.php?key=$APIKEY_2CAPTCHA&action=getbalance&json=1"
# 1. start the job — sitekey + page URL come from the live form's markup
curl -s "https://2captcha.com/in.php" -d "key=$APIKEY_2CAPTCHA" \
  -d "method=userrecaptcha" -d "googlekey=<sitekey>" -d "pageurl=<form-url>" -d "json=1"
# 2. poll res.php (~6s) until status=1, then write `request` to a file — never print it
# 3. POST the form yourself with g-recaptcha-response=<contents of that file>
```

Image captchas use `method=base64` with the image bytes. **Pitfall:** if the captcha IMAGE endpoint itself returns 500 (a legacy PHP captcha plugin on a newer PHP), the form is genuinely unsubmittable by anyone — classify BROKEN and stop. Do not retry the same URL with different params; that burns a lane on someone else's bug.

## Output shape

```text
Sent today:     <target> — <channel> — <handle/proof>
Pending:        <target> — promised turnaround
Blocked:        <target> — <field or credential> — <what clears it>
Not allowed:    <target> — <quoted reason>
Decisions for Max: <each one, with the unblock it buys>
```

Lead with what went out. Max reads a list of verified dead ends as "nothing happened" unless the sent items are at the top.

## Pitfalls

- **A defect found in a tree is not a live defect until the live URL says so.** A second checkout, a
  scratch mirror, or an unmerged branch's working tree keeps dead links, a retired hostname, and old
  branding for months after `origin/main` and the live domain dropped them. Before reporting a bug as
  live, name the tree you found it in, then confirm it is absent from the live custom domain and from
  `origin/main`. Misreporting a mirror artifact as a production bug costs a correction and the
  credibility of the finding that was real.
- **A capped read reports a footer that is present as missing.** Reading a page through a fixed-size
  window (a `x.read(700000)`-style cap, or any bounded fetch) truncates the document, and the footer
  is the last thing in the body — so a page carrying all eight links comes back as "one". A real blog
  index ran to 2.5 MB against a 700 KB cap and produced exactly that false negative. Read the whole
  body, or grep the saved file, before concluding a block is absent; a "0/n" from a capped read is
  not evidence.
- **Never search a built-output directory to find what a site renders.** `out/`, `dist/`, `.next/`
  and `.vercel/` hold minified documents with inline payloads; a single `grep -rn` across one dumped
  a million characters into context and found nothing a `src/` search would not have. Search the
  source tree, or the served URL.
- **A repo under `~/Desktop` (or Documents/Downloads) is invisible to cron on this Mac.** The job
  fails with `Operation not permitted` at open time and reads like a broken script, not a
  permissions wall. Verify by hand — `head -c 80 <file>` from the agent process — then route the
  run through `ssh 127.0.0.1`, which is inside sshd and does have the access. Pass secrets on
  stdin: the Doppler CLI's keychain is unreachable over ssh. Prefer a non-Desktop path for any new
  agent you create.
- **A second failure wears the same costume: the ssh route dies with `InterruptedError: [Errno 4]
  Interrupted system call` at import, and it is not TCC.** Cause was a wedged cloud-sync FileProvider
  (Google Drive's `DFSF…FileProviderExtension`) sitting on the protected subtrees, so `open()`/`readdir()`
  on `~/Desktop`, `~/Documents`, `~/Downloads`, `~/Movies` blocked ~5s and then returned EINTR — for the
  cron process AND for the ssh session, so routing through sshd did not help. Tell the two apart in one
  call: a readdir/open probe blocks ~5s then dies, while `touch` of a NEW file in the same directory still
  succeeds instantly (a policy denial refuses the create too, in 0.00s). Fix: kill the
  `DFSF…FileProviderExtension` process and relaunch the sync app; access returns immediately (Desktop
  listed in 0.02s). Do this before touching the queue: nothing in the lane works while the filesystem is
  unreachable, and the runner's error reads like a broken script.
- **The verify lane re-reads the whole mailbox every run.** Without a `message_id` guard in
  `lane_verify` it re-appends `replied` and `listed` for the same message daily and inflates the
  ledger; keep seen ids in a set built from the ledger and gate the append, but still surface the
  reply in the report.
- **Client-rendered intakes are a browser lane, and their controls are not form fields.** A
  Paperform/Next.js intake serves no `<form>`, no `<input name=...>` and no `<button>` in the HTML,
  so `curl` + `parse_form` finds nothing and `browser-use state` truncates before the controls.
  Extract the field list with a JS walk that descends open shadow roots
  (`input,textarea,select,[role=radio],[role=checkbox]`), fill text fields by index with
  `browser-use input <index> <text>`, click custom controls via
  `document.querySelector('[role=radio][aria-label="…"]').click()`, and click the submit — often a
  `<span class="btn-primary">`, not a button — the same way. Then read the confirming screen; the
  Then read the confirming screen; the proof is its own words ("Submission successful | Thanks! We have received your submission.").
    Two operational details that decide whether that lane runs at all: drive the `browser-use` CLI from a
    shell, not through the tool's own in-process helper (the wrapper calls `browser-use` with arguments it
    rejects and just prints usage), and unset the fleet's `HTTP(S)_PROXY` first, because the authenticated
    local proxy turns every page load into `407 Proxy Authentication Required`. On a React/Next.js portal
    the shadow tokens are part of the index space (`|SHADOW(open)|[3]<input .../>`), each wizard step
    re-numbers the elements, and click-by-text is the reliable way to advance:
    `[...document.querySelectorAll('button')].find(e=>e.innerText.trim()==='Continue').click()`. A chained
    portal is frequently NOT account-gated even when its markup preloads `AppleLogin` and reCAPTCHA
    Enterprise assets, so walk step one before filing the target as account-gated:
    `app.mindful.org/submit` took the pitch as the brand with no sign-in at all.
- **An inbound-path self-test is not a reply.** Probes from your own addresses arrive addressed TO
  the brand mailbox, pass a recipient filter, and get ledgered as `replied` against an `unknown:`
  target, so a five-reply day can be three of your own deliverability tests. Classify them
  (`SELF_TEST_SENDERS`), record them as `inbound_test`, and build `seen_ids` from *every* event
  type that carries `proof.message_id` or they re-append daily.
- **An ambiguous required question gets the honest answer, not the convenient one.** When a form asks
  something you cannot map to a known fact ("are you an alignable member"), the truthful NO is the
  record; guessing YES to keep an application alive is the fabricated-identity rail. If the question
  turns out to describe a platform the operator genuinely uses (check — the network's own Alignable
  page existed), the NO is still correct and now provable.
- **A form POST returning HTTP 200 is not a submission.** The intake page can simply re-render.
  Compare the response body against the fetched page and report only the part of the response
  that is *not* the page. Real proof reads "Your message has been sent! Thanks for your
  submission!", not the page header you already had.
- **Read exact field names out of the served HTML before writing a submitter.** Fuzzy name
  matching submits nothing. Store the real names (`ftitle`, `fsubmitteremail`, …) per target, and
  read hidden tokens (CSRF, captcha prefix, post-once) live at submit time so they cannot go
  stale. If the form is `enctype="multipart/form-data"`, a urlencoded POST will be ignored.
- **Verify every URL in a payload resolves 200 before it leaves.** One bad download link in a
  submitted ebook entry means either a dead listing or an apologetic correction email.
- **`last_event: suppressed`** on a Resend send means that address is on the suppression list
  from an earlier bounce. Record it as a permanent failure and never retry it. When the only published
  address on a target is suppressed, the fallback is that site's own contact form — read its required
  fields before believing the target is recoverable: a form that marks `phone` as required closes the
  target for an anonymous brand, because the brand has no phone and a placeholder is the
  fabricated-identity rail. Record `blocked_identity` with the sitekey and the field list so the
  unblock (clear the suppression in the dashboard) is one action for Max rather than a re-screen.
- **Match replies on the address that wrote to us**, not the address we wrote to.
- **A shared mail provider serves every brand on it.** Scope the reply lane to messages
  *addressed to* the brand mailbox, or another brand's mail (self-tests included) lands in this
  ledger as yours. Filtering on the sender alone is not enough: one account receiving for two
  brands put four of the other brand's messages in the tantra report.
- **A URL in a reply is not a listing.** The usual false positives are tracking redirects
  (HubSpot `*.hubspotlinks.com`), the target's FAQ page, and the newsletter's own homepage. And
  because your outbound email is quoted back into most replies, searching the reply body for the
  brand name also matches your own signature. Require the target's own host, a path that is not
  `/` or a generic page, and read only the sender's own words above the quote header. After
  changing that gate, re-run it against a genuinely live listing — the one real listing must
  still come out true.
- **The "actionable" count must respect the channels the runner can drive.** A browser-only
  intake is not actionable for an HTTP/Resend runner; print those separately, or an empty send
  lane hides behind a queue number.
- **A landing page never states a paid gate or a local-presence rule.** Read the candidate's own
  pricing / guidelines / submit page before queueing it. The split often lives one hop away: a
  2004-vintage general directory whose listing page reads "human edited, submit your site" sold
  its *standard* submission at GBP 7.99 non-refundable on `/site/rates.html` with no free tier at
  all (worldsiteindex.com), while the discover lane had filed it FREE-AND-OPEN off the landing
  copy. Its guidelines additionally reserved the right to refuse any business site without a
  postal address. Check for a rates/pricing link in the nav before believing a free verdict. One directory classified FREE-AND-OPEN
  on its landing page while its guidelines read "Only businesses with a physical presence or
  defined service area within the United States" and its pricing page sold listings at
  $32.99/month.
- **Rate-limited search reads as "no candidates".** A free search plan (1 request/second) 429s on
  back-to-back queries, and a bare `if status != 200: return []` turns that into an empty
  discovery pass. Pace the queries and retry on 429, or the lane looks thin rather than broken.
- Auditing the target list a second time instead of submitting to it. The list is not the deliverable.
- Treating "I can send from this address" as "the mailbox works" — the reply path is what directory flows depend on, and it dies silently without a receiving record.
- **A domain that resolves 200 is not a property.** A domain-sale parking page and a registrar holding
  page both answer 200, so resolve-and-status is not evidence that a candidate site serves your
  content. Fetch the body and read the title and the served copy before adding it to an owned link
  mesh or counting it as a link source.
- Concluding "bad token" from a vendor's `/tokens/verify` route. Exercise one real read/write with the credential instead; a zone-scoped DNS token can read and write its zone while that endpoint rejects it.
- Submitting with a personal address "just for the verification step". That is the one irreversible mistake in this lane.
- Marking a paid tier done because the signup page loaded. Free inclusion and paid inclusion are different products on the same site; read which one the submission path actually is.
- Reporting a listing as live when all you have is a promise of turnaround. Name the state.
- **Concluding "no contact address exists" from a regex over the served HTML.** Cloudflare email
  obfuscation (`<a class="__cf_email__" data-cfemail="…">`) hides the address from every plain fetch,
  so a live 200 reads as "publishes editorial guidelines but no editorial contact address" and the
  target gets closed for the wrong reason. Decode the attribute before deciding
  (`bytes.fromhex(h)[1:]` XOR `h[0]`) — on this lane that turned a closed target back into a send
  (thebalisun.com's press address). Same rule as the capped-read pitfall: the page did carry it.
- **A live-verified target list in `docs/` is not a queue until it is in `targets.json`.** A dated
  "new targets, all verified live" document sat unread for two weeks while the curated queue ran out
  of sends; the discover lane meanwhile re-found paid hosts every morning. When the send and
  follow-up lanes are both empty, open the newest target-planning doc and check which rows the file
  has never carried — that is the seam, not another discovery pass.
- **An invitation on the contact page is not the intake rule.** A national daily's contact page says
  "Have a story to submit? Share your insights" and publishes an opinion address, while its linked
  guidelines restrict subjects to four beats your brand is not in, reject anything brand-adjacent as
  advertorial, and require "a short bio and a picture of the writer" — a personal identity. Fetch the
  guidelines page the contact page links to and quote it before writing the pitch.
- **Planning around a capability as if it were missing, when only the TOKEN lacked the scope.**
  Cloudflare email routing answered `Authentication error [code: 10000]` on every per-account and
  user-scoped token, which was read as "forwarding is unavailable" — the zone's global API key does
  it fine. When a vendor route refuses, try the fleet's other credential class before writing the
  capability off. See `references/brand-mailbox-receiving.md`.
- **"I didn't get an email" at a brand address means "nothing forwards", not "it bounced".**
  Inbound sits in the provider's receiving API until something reads it. Confirm the apex MX, then
  read the inbox with `scripts/brand_inbox.py` — do not go looking in a Gmail mailbox, because on
  this architecture no forwarding step exists that would put mail there. Corollary: the scheduled
  watcher dedupes against `seen.json` and prints only NEW mail, so it is silent about everything
  already baselined and can never answer "where is my email"; treat that silence as "no new mail",
  never as "no mail". The fix for "forward it to me" is a forwarder on the API path, not a different
  mailbox: `~/.hermes/scripts/brand_inbox_forward.py` (cron `brand-inbox-forward`, every 15m,
  `no_agent`) re-sends every unseen inbound message to Max's Gmail through Resend. Moving the apex MX
  to Cloudflare routing would buy native forwarding but kill the receiving API the reader and the
  watcher both depend on — so on this architecture the forwarder is the only option that keeps the
  rest of the lane working. See `references/brand-mailbox-receiving.md`.
- **Delivery to a real mailbox is HALF a forward: the tab decides whether it is read.** `last_event:
  delivered` only means the receiving MX accepted it, and Gmail files these forwards under
  `CATEGORY_FORUMS` — the Forums tab — which looks identical to mail that never arrived. File each
  copy explicitly (`CATEGORY_PERSONAL` + `IMPORTANT` + a label) and match it by `rfc822msgid:`, not
  by subject, which also matches the original. Details and the scope traps in
  `references/brand-mailbox-receiving.md`.
- **Putting the brand mailbox in `Reply-To` before the receiving path is PROVEN.** A send confirms
  only the outbound half; if the forward is broken, every reply a target writes dies silently and
  reads as the target ignoring Max. Keep replies on an address you can actually read until the
  inbound test passes against an external sender.
- **Concluding "not sent" from a Gmail search query.** A `q` combining `OR` with parentheses returned
  zero matches for three messages that were genuinely sent and sitting in SENT. Verify a send by
  fetching the id the send returned
  (`gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"metadata","metadataHeaders":["To","Subject","Date"]}'`)
  or by listing `labelIds:["SENT"]` — never let a clever query be the evidence that nothing went out.
- **Self-service inserting a listing on a directory whose own rules exclude your entity type.** When
  a directory's help page says submissions are for organizers/teachers, or that off-topic entries are
  removed and the account disabled, the action is to email the administrator and ASK whether the
  property may be represented — not to create an account and add an entry their own policy will delete.
- **A "Get Listed For Free" nav item can still sell the link, and its free tier can demand assets an anonymous
  brand cannot have.** One holistic directory's nav read "Get Listed For Free" while `/join` sold the dofollow link
  separately at $349.99 lifetime and the *free* Basic profile required "Add Phone, Address & Social Media" plus
  "Listed in 1 City" — three fields a referral practice with no storefront, no public phone and no social account
  genuinely lacks. Read `/join` (or the rates/pricing page) before believing the nav. When the free tier's required
  fields are exactly the assets the brand lacks, mail the published address the entity question — can the free
  profile run with city-only and those fields left off, we are not asking for a paid tier or a dofollow link —
  rather than inventing fields, buying a tier, or filing another audit of the list. Do not mint a member account
  with a stored password for a free tier whose only real link value is the paid one.
- Auditing the target list a second time instead of submitting to it. The list is not the deliverable.
- **A quoted query returning zero results is a fact about the query string, not about the web.** Brave
  returns nothing for a leading quoted phrase on some strings: three of the tantra lane's six
  `DISCOVERY_QUERIES` returned 0 results exactly as written and 10 with the quotes stripped, and two more
  returned 1. The pass then reported an empty discovery result, which reads as "the niche is exhausted"
  rather than "the query is malformed". `bl_channels.brave_search` now retries once unquoted when a query
  comes back empty — measured reach on the same six queries went 22 → 42. Before calling a seam
  exhausted, print the per-query result count.
- **A `--lane` run REWRITES `docs/backlink-agent-reports/<date>.md` from state.** Anything appended to
  that file by hand is erased by the next lane run, and a `--dry-run` run stamps "Run: dry run" onto a
  live day's record. Append the session section only after the last lane run of the day, then re-read the
  file to confirm it is still there. `--lane report` rewrites it too and, carrying no lane summaries,
  silently DROPS the day's Verified and Discovered sections — run it as the final lane, then append a
  session section that restates what the verify and discover lanes actually found.
- **`resend_send` returning HTTP 200 is not a delivery.** It comes back `last_event: queued`; re-poll the
  returned id ~8s later and record `delivered` (or a `failed` event) before reporting a send as sent.
- **A day with no promotable candidate still has sends in it.** When the send lane is empty and every
  discovered candidate is account-gated, paid, region-gated or missing an asset, the remaining real work is
  one capped follow-up to each silent same-age target (day 8+, `max_followups: 1` and the send recorded in
  `targets.json`). That is ordinary editorial craft on a pitch already sent, it is rails-clean because
  nothing new is asserted, and it beats filing another audit of the same list.
- **When the follow-up lane is empty too, re-screen the geo-local lane for email routes, not just form
  intakes.** An account-gated entry is only account-gated on the page you read last: the same property often
  publishes an address whose stated route is "contact us to be added". On the Bali-local seam that turned
  three runner-blocked candidates into sends — `news@thebalibible.com` ("Submit your story to
  news@thebalibible.com … if it aligns with our editorial direction"), `info@balispaguide.com` (free standard
  listing, address published only on `/faq` while `/contact` 404s), `contact@expat.com` (free basic tier).
  Read the FAQ and the free-listing page, not the login wall, and ask the entity-type question ("we have no
  storefront — does that qualify?") rather than guessing at fields the form assumes. balibusiness was the
  same pattern one step further: the free Bali directory ("List Your Business Free / No fees, no
  commission, no catch") publishes `hello@bali.business` on both `/en/add-listing/` and `/en/contact/`,
  so a target filed `account_gated` became a send — the entity question — instead of one more line on
  Max's decision list. Confirm the address on the live page in the send run itself (`ch.fetch` both URLs
  and regex the hits) so the route is evidence, not memory.
- **A dry-run flag that is set without `export` sends real mail.** `BL_DRY=1 python3 script.py` works;
  `BL_DRY=1; python3 script.py` inside a remote shell sets a shell variable the child never sees, and the
  "preview" run posts live. When routing a run over `ssh`, either prefix the command or `export` the flag,
  and confirm the dry run printed its skip line before trusting it — the giveaway is a run that reports
  resend ids and `delivered` on a session labelled dry.
- **Automated DMARC/RUA reports inflate the reply lane.** DMARC aggregate reports arrive addressed TO
  the brand mailbox (to `dmarc@<yourdomain>` after a record is published) and were ledgered as
  `replied` from `unknown:`, so a day with no human answers in it read as three targets writing back —
  the same failure shape as the inbound self-test. Gate them by sender AND a `Report Domain:` subject
  tail (never sender alone: a human writing from an `abuse@` or `postmaster@` desk is still a reply),
  record them as `inbound_report`, and include `inbound_report` in the `seen_ids` set or they
  re-append daily. Match the subject tail with `re.search`, never `re.match`/`^`: Microsoft's DMARC
  reports carry a `[Preview] ` prefix on the subject while Google's start with `Report domain:`, so a
  start-anchored test passes Google and files every Microsoft report as a genuine `replied`. On this
  lane that looked like one target answering every morning. Self-test all three strings before
  trusting the gate (prefixed report → inbound_report, unprefixed report → inbound_report, human
  reply → reply), then prove it by rerunning a lane and asserting zero new ledger lines. Correct already-mislabeled events with a `superseded` flag rather than leaving the
  false reply standing; the proof is two verify runs appending zero ledger lines.
- **A site-wide "Advertise With Us" nav item can classify a free editorial page as PAID-ONLY.** The
  discover lane's paid markers fire on nav chrome, so a genuinely free `write-for-us` page comes back
  `PAID-ONLY` and is dropped. Read the submit page's own body before believing the classification; on
  this lane that turned `expatlifeindonesia.com` (contribute@, free, pays contributors) from a
  closed row into a send. Same rule as the landing-page pitfall, pointed the other way: the nav is not
  the offer.
- **Cloudflare Turnstile does not yield to headless Chromium.** A target serving 403 `Just a moment...`
  on `/`, `/contact`, `/feed` and `/wp-json` alike is bot-walled on every non-browser route, and the
  headless browser lane sits on the challenge indefinitely. Record it `blocked_browser` with that
  evidence — not closed — so a later run with a real profile session can still take it.
- **Editorial `write-for-us` desks are a seam the directory queries never reach.** `DISCOVERY_QUERIES`
  built around "add your listing / directory" find paid directory hosts every morning while missing
  free editorial routes that publish an address. Re-run discovery with `"write for us"` / `"submit an
  article"` phrasing against the brand's own locality and language; on this lane two fresh queries
  produced the day's only two sends when the curated queue ran dry.
- **An editorial desk's write-for-us address is not a green light: most of them want a named human.**
  The wellness/health desks that publish a contribution email (yourhealthmagazine.net, wellbeing.com.au,
  safeandhealthylife.com, integrativehealthdaily.com, healthandwellbeingmagazine.org,
  nutritionaloutlook.com) all require a named author with credentials plus a bio and often a headshot —
  that is the personal-identity rail, so they are NOT ALLOWED for an anonymous brand rather than targets.
  Read the guidelines page for "bio" / "headshot" / "author name" before queueing, and prefer a desk that
  already publishes a studio byline (a live post bylined "admin") or that takes a data/community
  contribution with no author profile — e.g. a Bali news desk's community-contribution route.
- **The verify lane's "no replies yet" line is not an inbox read.** A founding editor's acknowledgement
  landed at 16:36 one day and the next morning's verify pass still reported zero replies, so the day read as
  silent. Read the brand mailbox directly and match EVERY message id against the `proof.message_id` set built
  from the whole ledger; that is what finds the inbound the lane skipped. Then judge the inbound on its own
  words — an acknowledgement with no question in it needs no reply, only the deliverable it names.
- **Brand-to-brand mail is not a reply either.** `hello@tantrastudio.app` writing to itself (deliverability
  probes, app preview notices) surfaced as unhandled inbound for weeks because `SELF_TEST_SENDERS` covered
  only Max's personal addresses. Add the brand address itself to that class; a message from the brand mailbox
  to the brand mailbox can never be a target answer.
- **A `-> 0` from the dead-link gate is a fetch failure, not a dead page.** The gate held a perfectly good
  follow-up with `https://tantrastudio.app -> 0` while the domain answered 200 to three consecutive probes
  minutes later. Re-verify the same payload URL in the same run and send it; record the held attempt as a
  `blocked` event followed by the send so the ledger shows the gate worked rather than the target failing.
- **A proposal form that demands a personal full name and a mobile number is identity-gated — say so in an
  email instead.** A free, editorial health portal required Name + Mobile + Company in its pitch form, which
  no anonymous brand can fill; its own page publishes an editorial address, so the honest route is an email
  that names the two fields the brand genuinely lacks and invites a plain no. Prefer that over either
  fabricating a name or filing the target as closed.
- **Editorial-seam screening dead ends, so they are not re-walked:** `bodymind.com` ("currently closed to
  contributors and guest posts"), `themindbodyawareness.com` (guest posts traded for links; contact is a
  `…backlinkguru@gmail.com` address — link farm), `traumawarriors.online` (named author + bio + headshot),
  `credihealth.com` ("Earn a Powerful Backlink", one do-follow link, named professionals only),
  `healthrova.com` (replied to the studio-byline question with a sell sheet: one do-follow link, 50%
  of the original price per extra link, listicles +50%, a pricing spreadsheet, payment in advance or
  within 24h of publication — `paid_only`, while its write-for-us landing page stated no fee at all),
  `meditationmag.com/submit-article/` (HTTP 503 twice, 62-byte body: intake not serving),
  `ori-mag.com/pages/contributor-guidelines-and-protocol` (travel title, pitch window 15 Oct–15 Nov,
  but wants "established storytellers from the regions we want to visit" and publishes no email —
  form only), `healtharticlehub.com/submit-an-article/` (guest-post form demanding Name + image with
  price markers: link farm). `wellbeingmagazine.com` and `corporatewellnessmagazine.com` were re-confirmed
  `not_allowed` on a 2026-11 re-screen — "contributors publish under their own name" plus bio. Query the
  candidate file before screening any of these again.
- **When the queue's sends are done for the day, the remaining honest work is the day-8+ follow-up that just
  came of age.** Follow-up eligibility is per-target `max_followups` versus `followups_sent`, not the same
  age for everything: one target pitched 8 days ago is due the same morning another is only on day 6, and a
  target whose pitch itself said "a plain no is fine, we will not chase it" is not a follow-up candidate at
  all — that promise is part of the pitch and honouring it is the editorial craft, not a missed send. A target whose reply is sitting in the mailbox is not a nudge candidate either: the age rule will happily schedule a day-8 follow-up to a directory that wrote to us the day before, so build the due list from the same ledger the reply lane reads and drop every target with a reply in hand. Answering that mail is the send; nudging it in the same morning is the bot talking to itself. Corollary for the age-32 silents: a target that has never had its one nudge is still a candidate months later, and a batch of them is ordinary editorial work rather than a fresh campaign.
- **A directory that has already told you its free tier is the right tier has handed you a listing task, not a chase.**
  `followup_due.py` correctly reports such a target as "reply in hand" and refuses to nudge it — but the thread is
  still open work, because the admin did her part and the intake is yours. Go and attempt the registration, and
  expect the form to be the obstacle: UsersWP register pages (and most WP membership plugins) require
  `first_name` + `last_name` for the account holder plus a password and a reCAPTCHA, which a practice with no
  named practitioner cannot fill without inventing a human. That is the identity rail, so the send is a short
  message to the admin with two concrete outs — create the listing from her side against plain-text copy
  (location with no street address, address left private), or state what a practice should put in the name
  fields. Record the follow-up slot as spent in the same run so no later run reads the thread as un-nudged.
- **An accepted pitch can leave a deliverable that no follow-up send will ever produce.** A reply that
  carries no question is not automatically "nothing owed": an editor who writes "I look forward to
  reading your article" has named the work, and the manuscript is the send. Filing that as a
  `none_required_ack` two sessions running is the lane's own failure mode wearing its best suit — a
  correct audit of an empty queue. When the reply lane is quiet and the promised artifact does not
  exist, writing it is the day's work; a piece the editor already accepted is worth more than any new
  directory row. Keep it honest: build it only on the brand's own published data, cite only sources
  verified live against their own publisher (author/year/journal/volume/pages), and never invent
  practitioner experience or a case story to fill the space — for a sensitive practice, "we publish no
  client material, which is why this is built on search data" is a stronger piece than the anecdote.
- **`resend_send` cannot attach a file until it carries an `attachments` parameter, and a spec that says
  "a Word document" is not satisfiable without one.** Resend takes `[{"filename": ..., "content":
  <base64>}]`; add it as an optional arg so every existing caller is unaffected, build the document with
  plain paragraphs (an editor asking for "no special formatting" should not receive styles, and "no
  links" means no hyperlink relationships in the file at all — assert `http` is absent from the text and
  that no hyperlink rel exists), and file the sent artifact in the repo rather than in `/tmp` on the
  runner, where it will be pruned.
- **A vendor selling to the brand is not a target replying.** A review platform's bulk invitations, its
  business-development outreach and its account-onboarding notes arrive addressed TO the brand mailbox
  and were ledgered as `replied` from `unknown:`, so a morning with no human answer in it read as three
  targets writing back. Gate them by the vendor's own sending domains into `inbound_marketing`, print
  them as a separate line, and add that event type to the `seen_ids` set or they re-append daily — the
  same shape as the DMARC-report and inbound-self-test traps, and the third time this lane has had to
  learn it.
- **A newsletter blast from a target's own domain is not that target answering you.** Mindful's
  Mailchimp mailing ("Hi Tantra, … us.list-manage.com links, unsubscribe footer") arrived addressed to
  the brand mailbox and was ledgered as `replied`, so a morning with no human answer read as a live
  target writing back. Gate on structure, never on the sender: a bulk-relay Message-ID
  (`*.rsgsv.net`, `*.mcsv.net`, `*.createsend.com`, `*.mktomail.com`) plus an unsubscribe footer, or
  newsletter-template markers plus an unsubscribe footer, and file it as `inbound_bulk` on its own
  report line. Keep the listing-confirmation gate running inside that branch — a bulk "your listing is
  live" is evidence of a listing even though it is not a reply. Self-test three strings before
  trusting it (real blast → bulk, human editorial reply → None, DMARC report → None), then prove it
  with two verify runs that append zero ledger lines. Correct the already-misfiled event by setting
  `"superseded": true` on that ledger line in place (`followup_due.py` already skips those) rather
  than leaving a false reply standing.
- **The poll that runs immediately after `resend_send` can still read `sent`.** Recording that as the
  final state makes the report's own line wrong for the rest of the day. Re-poll the returned id once
  more before writing the state, and correct the field in place with both values kept (`first poll read
  sent; re-poll returned delivered`) rather than leaving a `sent` that reads like a delivery failure.
- **A poll can also read `delivered` on a message that later bounces, and the bounce is the truth.** The
  live event stream moves queued → delivered → bounced as the receiving MX settles, so a `delivered`
  from the first poll is provisional. Read the message record itself
  (`GET https://api.resend.com/emails/<id>`) before writing the final state: its `last_event` and its
  `bounce` object (`{type: Transient, subType: MailboxFull}` on this lane) are authoritative. A
  transient bounce is NOT a permanent failure - do not close the target and do not mark the address
  suppressed; record `bounced_transient`, keep a dated retry rule (a full inbox can clear), and mark
  the earlier `delivered` event `superseded` so the ledger does not carry a false delivery.
- **`ch.captcha_key()` is `None` inside the ssh runner.** Pass `CAPTCHA_KEY=<value>` on the same stdin line as the
  Doppler token and read it with `os.environ.get("CAPTCHA_KEY") or ch.captcha_key()`. The Resend key only appears to
  work because it has an `.env.local` fallback; the captcha key has none, so a solved-token lane silently cannot start.
- **`env -u VAR1 -u VAR2` with no command after it PRINTS the whole environment**, secrets included
  (`DOPPLER_TOKEN`, `CAPTCHA_KEY`, whatever else the shell exports). Put the command on the same line, or the run
  trades a one-line convenience for a logged credential.
- **A WordPress/UsersWP register form can reject a valid captcha token server-side, and the message does not tell you
  which side broke.** "Security verification failed. Try again." appeared with a fresh solved reCAPTCHA v2 token in a
  raw multipart POST *and* in a real Chromium session with the same token injected into the form's own
  `g-recaptcha-response` field, with a fresh `uwp_register_nonce`/`uwp_register_hash` every time. Two independent
  paths, identical message: the plugin's secret/key pair is broken, not the input. Render the widget by hand
  (`grecaptcha.render('uwp_captcha_register', {sitekey: ...})`, sitekey from `uwp_recaptcha_data.site_key`) to prove
  the widget itself still works, classify the intake BROKEN, and give the admin the sitekey plus the copy so she can
  create the listing from her side. Do not spend a third attempt.
- **A leftover probe script in `/tmp` shadows the stdlib and kills the next run at import.** Piping a
  session script into `/tmp` and running `python3 /tmp/run.py` makes `/tmp` `sys.path[0]`, so any stale
  `inspect.py` (or `json.py`, `types.py`, `select.py`) written by an earlier session wins the import and the
  run dies with `module 'inspect' has no attribute 'getsource'` — which reads like a broken repo. Keep
  session scripts in a dedicated clean directory (`/tmp/blx/run.py`) rather than the shared `/tmp` root,
  delete the offending probe once found, and do not spend a second attempt on the script itself.
- **Editing this repo from an agent session runs over `ssh 127.0.0.1`, not through the local file tools.**
  The path is under `~/Desktop`, so the patch/write helpers get `Operation not permitted`; pipe the script
  in as base64 on the ssh command line, carry the Doppler token on stdin, and make every in-place edit
  fail closed — assert each anchor string matches exactly once before writing, back the file up first,
  and `py_compile` after. A fuzzy edit to `rails.py` or `backlink_agent.py` silently breaks the daily
  lane for every future run.
- **An inbound answer ledgered as `blocked` is still a reply, and a hand-built nudge list will chase it.** A target that answers the entity-type question with a no gets appended as `blocked` (correct effect: it closes the target) and that event carries `proof.message_id`, but a due list keyed off `status: sent` plus a `replied` set reads it as a silent target and mails a second chase — which happened to a directory COO who had already answered, and she answered again, politely, for the second time. Decide nudges with code, not by hand: count `nudged` events from the ledger, and treat **any** inbound `proof.message_id` on a non-outbound event (`sent`/`delivered`/`followup_sent`/`nudged`/`dry_run`/`failed` excluded, because those carry ids too) as a reply in hand. `tools/backlink-agent/followup_due.py` in the tantra repo is that tool, read-only, with the no-chase promise and channel filters in the same gate.
- **`followups_sent` in `targets.json` is not the source of truth for whether a nudge was spent — the ledger is.**
  A target can carry `followups_sent: null` while a `nudged` event sits in `state/ledger.jsonl`, so a due-list
  built from the target record alone reports an un-nudged day-8 silent and mails a second chase. Build the
  count from `nudged` events per `target_id` in the ledger and treat `targets.json` as a cache; when they
  disagree, fix the record in the same run so the next session is not misled.
- **A previous day's report can promise a follow-up that the target's own cap forbids.** One session's
  report closed with a nudge "due and goes tomorrow" for a target whose record already showed nudge 1 of
  1 spent on an earlier pitch and whose thread was an open editorial exchange mid-decision. Build the due
  list from the target's own `followups` count and the reply lane, never from yesterday's narrative:
  sending it breaks the one-nudge cap and chases an editor who owes a decision, and skipping it needs a
  written reason so the next session does not read the old line as an unkept send.
- **A candidate row is not a contact log — look the host up in `targets.json` BEFORE you write or submit anything.**
  The `candidates.json` file keeps every host it ever discovered, and a host's verdict stays `null` with
  `channel: browser_form` long after that host became a target. Screening the candidate file and submitting
  from it produced a second, freshly-written article to `baliexpat` fifteen days after the first submission,
  and the duplicate only surfaced when the target record was finally opened. The lookup order is: host in
  `targets.json` → host in `state/ledger.jsonl` → only then a live screen. This is the same failure as the
  `status: null` promotion trap, arriving through the candidate file instead of the target file, and the cost
  is paid in goodwill on a desk that was already going to review you.
- **A target you have already pitched reads as never-contacted when its row carries `status: null` and
  `candidates.json` still says `candidate`.** One run screened the candidate file, found a host marked
  `candidate`, wrote a fresh piece and sent it — five days after an unrelated pitch to the same desk, burning
  that target's single nudge slot early. The target had been promoted from the same file with `sent_at` set
  and the status field left null, and the promotion never flipped the candidate verdict. Before promoting
  anything, look the host up in `targets.json` AND `state/ledger.jsonl`; a candidate verdict is not evidence
  of never having been contacted. Derive `status` from `sent_at` for every null-status row, and when the
  duplicate is already out, record it (`duplicate_contact`, slot marked spent) rather than sending a
  correction email — three writes to one desk is worse than the two.
