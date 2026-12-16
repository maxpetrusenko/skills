# Pricing: price-removal sweeps, A/B display test, and price privacy

> Moved verbatim out of SKILL.md in the 2026-09-10 size split (SKILL.md was 109,289 chars). Content is unchanged.

## Price removal sweep (2026-08-14, commit `d5eacf2`, live + pushed)

Max: "for tantra teachings remove price. but we have private + group classes
different levels. image shows not bali. so remove in phrase that you mention
bali". Removing price from a session/teachings page is a SIX-SURFACE sweep —
missing any one leaves a stale "$222" or dead A/B hook:

1. detail page `detail-facts`: both `<span class="detail-fact price-fact"
   data-ab data-ab-price>` AND `<span data-ab-cta>` blocks.
   **PITFALL: these spans are NESTED — a naive re.sub removes the outer
   price-fact but leaves orphan `<span class="val">from $222</span>`
   fragments glued onto the Format fact line.** After removal, grep the
   Format line (`grep -n '\$222' <page>`) and fix the line directly if
   remnants remain.
2. The `<h2>Price</h2>` body section (regex must tolerate line breaks:
   `re.sub(r'<h2>Price</h2>\s*<p>[^<]*\$222[^<]*</p>', ...)`).
3. JSON-LD: remove the `offers` price line AND fix the FAQ price answer
   (replace "$222 USD per session" with the new format/pricing-by-inquiry
   wording).
4. meta description + og:description (they repeat the price or the old
   "1:1 private" wording).
5. sessions.html CARD for that slug: remove its `price-row` div AND
   `data-ab-cta` div, keep the `card-link` Details arrow. Cards are
   div-based — locate the card block by finding the href line then walking
   UP to `<div class="card media-card">`, rebuild that block with the two
   divs stripped (block-depth tracking works: count `<div`/`</div>`).
6. Verify page + sessions.html both show `$222` count 0 for that slug
   (other cards legitimately keep their prices).

**Location-claim rule**: when Max says an image "shows not <place>", the
caption AND eyebrow AND meta/og descriptions must not claim a location the
image doesn't depict. E.g. tantra-teachings image is a generic group
practice circle → caption "Tantra teachings — group practice circle"
(no Ubud/Bali), eyebrow "Teachings · private & group · all levels",
meta without location. A stock Unsplash hero never proves Bali; only say
the location if the image actually shows it or the offering is
location-bound.

## PRICE DISPLAY: PUBLISHED RANGES, PRACTITIONER CONFIRMS (current standing decision — supersedes every earlier price-removal sweep)

**The site publishes tiers as ranges and the practitioner confirms the final figure.**
Figures Max approved: sound healing from $100; tantra massage 90 min from $200, with the
typical $200–$500 span across practitioners stated alongside; private 3-hour session
$1,000; Ubud from $250; Goa from $150; couples / multi-practitioner / extended formats
have no published number and stay "confirmed privately before booking". Standing line:
rates vary by practitioner, city and duration, and the practitioner confirms the price
with the client before booking. Never invent a duration tier Max did not give, and never
collect or ask for client budget (that part of the earlier directive still holds).

**Why the reversal — price is asked in the FIRST inbound message.** "When are you
available? And how much?" is a real opening line, so a site plus agent that answers
"pricing varies by practitioner" refuses the question that starts the conversation.
Re-runnable hard evidence from the local store (`wacli`, read-only, no sends):

```bash
wacli messages search "how much" --limit 500 --json --read-only   # 214 inbound hits
wacli messages search "price"     --limit 500 --json --read-only   # 79 inbound hits
wacli messages search "cost"      --limit 500 --json --read-only   # 99 inbound hits
```

Inbound country codes seen in that set include +49, +31, +39, +65, +60, +971, +91, +86,
+44 — the same query is the evidence for the locale set, and the count is the argument
when someone proposes hiding prices again.

Mechanics that matter: keep the ranges **crawler-visible in HTML** (assistants do not
reliably execute JS), keep the numbers in ONE data file with a small generator plus a
divergence check instead of hand-copying them across pages, and keep the old A/B price
test out (`ab-test.js` is deleted). The six-surface removal recipe above is still the
correct procedure if a price ever has to come off a page; the blog sweep left 0 `$`
figures, which is exactly why the price page is the single place a figure lives.
CI now runs `site-tools/check-analytics-wiring.py` (fails on placeholder beacon token,
missing analytics.js, or test scripts before analytics.js) + `check-jsonld.py`.

## The price page's live wiring, and the gate that fights it

- Numbers live in `site/data/pricing.json` and are rendered into marked regions of
  `site/pricing.html` by `site-tools/gen-pricing.py`; `gen-pricing.py --check` fails on drift.
  Never type a figure into a page by hand, and never publish a duration tier Max did not give.
- `site-tools/check-card-pricing.py` runs on the DEPLOY path and fails on ANY visible
  `$<digits>` site-wide, so publishing prices requires adding that one page to
  `PRODUCT_PRICING_EXEMPT` with the reversal recorded in the comment block. Keep it a single
  path added to the existing exemption class: the `card-link` and `price-disclaimer` rules must
  still apply to the price page, and every other page keeps the private-pricing rule.
- Because that gate scans VISIBLE text across the whole site, no other page reprints a figure:
  `faq`, `sessions`, `inquiry` and the session detail pages carry one neutral line plus a link
  to the price page. Course product pages are a different case — real fixed product prices
  (`courses.html`, `shibari`, `tantra-online-course`, and the `lib/courses.json` registry), already exempt.
- **PITFALL — fabricated fixed prices in JSON-LD, invisible to the gate.** Session detail pages
  carry invented `Offer.price` values (`"price": "222"` on several, `"price": "400"` on couples)
  that contradict the published ranges and the rule that couples carry no figure. No gate sees
  them: `check-card-pricing.py` strips `<script>` before scanning, so a claim living only in
  structured data is unguarded — assert structured-data claims with a direct grep
  (`grep -rn '"price"' site/sessions/*.html`) as well as with the JSON-LD checker. Replace them
  with the range pattern the price page uses (`AggregateOffer` + `lowPrice`/`priceSpecification`).
- Anything that adds or removes `Offer`/`Review` nodes changes a route's `shape-digest`, which is
  ERROR band, so the deploy fails until the structured-data baseline is re-recorded. Re-record it
  once, LAST, after every lane has landed — `--update-baseline` recomputes the whole snapshot, so a
  mid-flight run also re-records siblings' in-flight routes. Check the diff moves only for your routes.
**PITFALL (2026-08-19, CI caught it)**: removing a price answer from FAQ JSON-LD can
leave a bare text line instead of `"acceptedAnswer": { "@type": "Answer", "text": "..." }`
— run `python3 site-tools/check-jsonld.py site` locally before pushing.

**WA ROUTER RESTORED (critical correction)**: the availability-ping router (v3/v5)
was NOT live — it was clobbered 2026-08-16 23:13 ("v3 router lost"; ownership doc
says so) and the live loop was conversational-only with NO routing/rotation and
cli-pings-v1.txt empty. Restored 2026-08-19 from `wa-cli-loop.sh.bak-full-20260817`
+ `wa_pipeline.py.bak-agent-20260817` (extract_intent/route_lead) + booking SLA
watchdog (Max 08-19: appointment must be scheduled within 24h, target 12h; no
booking → rotate; client problem report → rotate immediately; exhausted → Telegram
escalate). Loop now: known-thread memory (any prior exchange → LLM with history,
never fresh greeting), facts ledger (`~/.hermes/evals/tantra-whatsapp/facts.json`,
injected as "Already known about this client"), audio transcripts sidecar
(`audio-transcripts.json`, substituted into history), MEMORY_RULES in both LLM
prompts ("NEVER re-introduce... NEVER re-ask... apologize + restate + one next step").
State: cli-pings-v1.txt (pings), cli-routed-v1.txt (SLA watchdog rows).
**PostHog heartbeat watchdog**: `~/.hermes/scripts/posthog_heartbeat.py` (mini,
daily 9:10 cron) alerts Telegram if zero ts_* events in 24h — needs
`POSTHOG_QUERY_API_KEY` (phx_...) in mini `~/.hermes/.env` (public phc_ key can't
query); logs NO-QUERY-KEY until added.
