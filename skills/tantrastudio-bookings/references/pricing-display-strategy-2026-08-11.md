# Pricing Display Strategy — Research & Recommendation (2026-08-11)

**Question Max asked:** "Remove prices from the website so people reach out directly?"
(We have lots of services, practices, options, and packages.)

**Recommendation: NO — keep prices as ranges ("from $X"). Do not fully remove them.**
Optionally add a packages/options section; never flip the whole site to hidden
pricing on a hunch. If Max insists on testing removal, A/B on 1-2 session pages
only for ~2 weeks and compare WhatsApp lead quality.

---

## Evidence (web research, 2026-08-11, Brave + scrapling)

1. **"Contact for pricing" is the worst option.**
   - ChartMogul 2024 (via successknocks.com): "Contact for pricing" pages carry a
     **38% higher bounce rate** than pages with explicit pricing.
   - HockeyStack analysis of 31M visitors / 80 B2B SaaS: non-transparent pricing
     pages convert worse.

2. **Ranges pre-filter to qualified leads.**
   - r/smallbusiness consensus (Dec 2025, sampalman222): switching from "request a
     quote" to packages with price ranges produced **fewer leads, but much better
     ones** — less haggling, fewer "I didn't know it cost that much" conversations,
     more people with a budget in mind. Quote: "For services, 'packages starting at
     X' or clear ranges tend to filter out the freebie hunters."
   - kejoola.com (Feb 2026): the worst thing is making prospects contact + email-tag
     just to learn they're out of budget. Middle ground (ranges/tiers/quote form)
     wins when services have some standardization + customization.

3. **The niche norm is transparent pricing — hiding makes you the outlier in a
   trust-driven market.**
   - Competitor spot-check: TOA Tantra (Las Vegas) publishes a Sessions & Prices
     page; Morningstar Tantra publishes $400/90min packages; Rosie Tantric has a
     massages-rates page; TantraMassageAtlanta answers "$625 for a 2.5hr session";
     a Dallas directory lists "$150+ per session". None hide pricing.
   - In a niche where clients are already anxious about discretion, opacity reads
     as "what are they hiding?" — price transparency is a trust signal.

4. **When hiding IS justified:** only when a service genuinely cannot be priced
   without extensive consultation (kejoola framework). Tantra doesn't qualify —
   the store already has real price data per lane.

## What this means for Tantra Studio

- Keep the current framing: **"from $222" / "from $400" / "$150–300"** +
  "indicative, varies by practitioner — confirmed privately" (already grounded in
  `data/tantra-store.json`; do NOT hardcode a list that contradicts the store).
- The "reach out directly" outcome Max wants comes from the **WhatsApp CTA +
  concierge handoff** (`/inquiry`, wa.me prefills, chat widget → booking intent),
  NOT from hiding numbers. The Spain regression case proved the funnel converts
  when booking-intent clients get referred properly.
- Higher-leverage move than removal: **add a packages/options section** organizing
  the 5 practice lanes (Novice / Somatic / Movement & breathwork / Energy /
  Lingam & yoni / Couples) into tiers with ranges — matches how the successful
  Reddit thread structured web-design packages, and gives visitors a reason to
  reach out.

## If Max overrides and wants removal anyway

- Scope it as an A/B: remove prices from 1–2 session detail pages only, keep
  everywhere else, compare WhatsApp lead quality for 2 weeks.
- If full removal is ordered anyway: update in lockstep — session pages, home,
  FAQ JSON-LD + visible copy, `src/concierge.js` `buildInstructions()` (it quotes
  $222/$400/$150-300), `llms.txt` summary, and the detail pages' JSON-LD `Offer`
  blocks. Any price change touches all of those (see marketing-site copy rules in
  the parent SKILL.md).
