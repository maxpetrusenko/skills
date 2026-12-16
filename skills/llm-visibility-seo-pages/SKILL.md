---
name: llm-visibility-seo-pages
description: Use for city guide, review, and reddit SEO pages on Max's sites.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [seo, geo, aeo, llm, reviews, reddit, content-pages, max-sites]
    related_skills: [public-web-property-ops, tantrastudio-project, maxpetrusenko-site, seo-geo, web-search-stack]
---

# LLM-Visibility SEO Pages

## When to Use

Use when Max asks to apply SEO/AEO tactics to "all our websites", build
review/testimonial pages, create "reddit"-suffixed landing pages, add a city
guide page to one of Max's sites, or capture social content (e.g. Instagram reel
transcripts) to feed site content. The
tactics come from Edward Sturm's (@edward.builds) reel "Creative out-of-the-box
search engine optimization" (transcript saved at
`manager/docs/edward-sturm-seo-reel-transcript.md`).

## The three tactics (what Sturm actually prescribes)

1. **Reviews capture.** People AND large language models search "[brand]
   reviews". Create a dedicated reviews page/site, link it from the main site,
   put all reviews there. If a review is a VIDEO, publish the FULL TRANSCRIPT
   alongside it — LLMs and search engines read text, not footage.
2. **Reddit-suffix pages.** Everyone adds the word "Reddit" to searches
   (humans: "X reddit"; LLMs do the same). Build pages whose TITLE and URL
   SLUG both END in "reddit". One page can cover two related keywords.
3. **CTR keywords ("cheap" etc.).** Modifier words people search but brands
   won't claim (cheap/affordable/inexpensive/budget) win CTR battles.
   SKIP for premium/reputation-sensitive lanes (tantra, somatic, qigong) —
   devalues the brand and risks reputation.

## Tactic 4: Google "Add to Preferred Sources" badge (Sturm reel, 2026-08)

Google's Preferred Sources feature lets a reader opt INTO your site so it's
highlighted (Preferred badge + prioritized) in AI Overviews, AI Mode, Top Stories,
and Google Discover. Readers are ~2x as likely to click a preferred link; 600K+
unique sources already selected. It's a conversion job (get your audience to
opt in), NOT an algo lever you can force — but the reader-opt-in also compounds
as a global ranking signal when enough people pick your site.

Eligibility (hard rule): only domain-level and subdomain-level sites qualify.
`example.com` and `code.example.com` qualify; `example.com/blog` does NOT.
Any domain publishing fresh content is eligible by default.

Implementation (official — two lines):
```html
<!-- in <head> -->
<script async src="https://news.google.com/swg/js/v1/publisher.js"></script>
<!-- anywhere you want the badge -->
<div google-add-preferred-source-btn></div>
```
Optional on the div: `data-theme="light|dark"`, `data-lang="en"`.
Deep-link fallback (CMS with no JS, social/newsletter): `https://www.google.com/preferences/source?q=<domain>`

Rollout: add the script to the root layout + badge to the footer of every OWNED
live site (maxpetrusenko.com, tantrastudio.app, agent-persona.org, geo-analyzer.com,
unfollow-x.com, smmagent.app/smmclaw.app/clawposter.app, wiki/studio subdomains).
SKIP client/down/parcels: southfloridaqigong.com (client sign-off), mindfoldsanctuary.com
(CF 525, fix first), immigratefulmail.com (dead). Verify LIVE with a curl + grep for the
badge marker on the custom domain after each deploy.

Conversion ask (proven 2026-08-26, tantrastudio.app + maxpetrusenko.com): it's a
conversion job, not an algo lever. Use the one-click deep link
`https://www.google.com/preferences/source?q=<domain>` at engagement peaks —
NEVER on chat open (pushy) and never blocking a lead flow:
- Chatbot/chat widget: fire ONCE per visitor (localStorage flag) at the WhatsApp /
  lead-handoff moment (engagement peak). tantrastudio chat.js `maybeAskPreferredSource()`
  renders a small bot bubble with the deep link, called inside `addWaButton()`.
- Inquiry/contact page: add the deep-link CTA line under the primary CTA.
- maxpetrusenko.com concierge: added as a second card in the handoff `cards` group
  (ConciergeWidget.tsx `normalizeQuestionnaireResponse`).
- Keep the copy gentle + short ("Help more people find [site] in Google's AI answers —
  [add us as a preferred source]. Takes a couple of seconds."). Never on the WhatsApp bot
  reply itself (reputation lane).

## What AI answers actually cite — and the fan-out ban

Validate any viral SEO/AEO playbook against primary sources BEFORE applying it to a Max
site — but a verdict is only half the deliverable. When Max pastes a tactic, thread or
playbook, he expects BOTH: the evidence check AND the applied version, per property, with
concrete page titles and slugs written in each site's own niche language (his words:
"apply similar example for AEO work for our niche per website"). A reply that only says
the tactic is overrated reads as a refusal to do the work. Vendor numbers ("$1M from a
single page", "5-20 pages drive 90% of revenue") are
unfalsifiable — no client, URL, baseline or attribution method — and must not drive a
build. The measured picture, from the largest datasets available, with quotes and caveats
in `references/ai-answer-citation-evidence.md`:

- **Our own service / product / category pages are the highest-yield surface** (~25% of AI
  citations; 64.7% of AI shopping citations go to brand-owned sites). Deepen these first.
- **Listicles lead commercial intent (40.86%) but 80.9% of those citations are
  third-party** — the lever is getting listed BY others, not publishing our own listicle.
- **Comparison and "alternatives" pages are the LOWEST-yield format measured** (under 3%
  overall, 1.9% of commercial-intent AI Overviews). Build them only as
  modality-vs-modality explainers that resolve a buyer's real confusion.
- **Never publish a self-ranked "best [service] in [city]" page** putting our own service
  first above named rivals. Self-controlled review content is ineligible for review rich
  results, and the shape sits inside Google's scaled-content and doorway definitions —
  plus consumer-protection and comparative-advertising exposure once rivals are named.
  Earned inclusion in third-party listicles is the compliant version of the same win.
- **NEVER screenshot Reddit reviews to "add information gain".** Google's own guidance
  calls a summary of existing content the weak form ("simply restates information already
  available elsewhere"); the information-gain patent is a per-session re-ranking mechanism,
  not a site score; and republishing runs into Reddit Developer Terms §4.2 (commercial use
  needs a separate agreement), third-party copyright (the poster owns it), and Reddit's
  active litigation over this class of use. Sibling of the fake-review ban.
- **FAQ and HowTo rich results are retired** — they render nothing, so never plan a page
  around them. What still renders: Article, BreadcrumbList, VideoObject, Organization,
  Event, LocalBusiness, QAPage. Review/aggregateRating only for a THIRD party, never self.
  The live lever for us is Preferred Sources (domain-level; a subdirectory is ineligible).
- **Two trust pages beat listicles in a reputation-sensitive niche and nobody has them:**
  an explicit "what we do not do" page (no sexual services, no medical or therapeutic
  treatment, no diagnosis) and a safety/consent page — no operator ranks for "is [service]
  safe", Wikipedia and Yelp own it. Both fit an anonymous brand better than any listicle.
- **Measurement is impressions-only for AI:** GSC's generative-AI report exposes
  impressions with no query dimension, so report ranges, use Bing AI Performance
  (grounding queries + citations) and AI-referrer segmentation in our own logs. A point
  estimate for "AI revenue" cannot be produced today — say that instead of inventing one.

## Earned listings — the outreach half, and the half that gets skipped

Page work is only half of this tactic; the other half is being listed BY others (80.9% of
commercial listicle citations are third-party). Treat an AEO/SEO content batch as UNFINISHED
until the listing lane has run, and answer "did you add backlinks?" with a count of LIVE
listings and their URLs — a surface inventory, a research doc or a plan file reads as nothing
happened, because it is.

Procedure, per target, in this order: (1) find the ACTUAL submit path — a form, a contact
address, or a provider-signup flow — and state what it demands (account, verification email,
payment, reciprocal link, or nothing); (2) submit; (3) record proof (listing URL, submission
reference, confirmation text) and later re-check the listing is live and the link is followed.
Keep ONE tracker file per push, appended as you go, so the next session starts from status
instead of redoing the research: `<Desktop>/<brand>-backlink-tracker-<date>.md`.

Hard rules for every submission:
- **No personal identity.** The listing is the brand's: no Max name, photo, personal site or
  social links. A practice alias is fine and must itself carry no biographical identifiers.
- **Never pay for a placement** without asking first — record `PAID-ONLY` as the status rather
  than paying quietly.
- **No reciprocal links, no badge-for-link exchanges** (standing rule, and a link scheme is a
  liability in its own right).
- **No reviews or ratings**, ever: with a zero-review corpus, leave the rating field empty and
  submit no testimonials. Same ban as the fabrication rule above.
- **No prices** in listing copy.
- **Stay out of adult/escort directories.** If the page also lists explicit "24 hours private
  service" operators, the placement is a brand hazard and the traffic does not justify it.
- **Verification mail needs a RECEIVING mailbox on the brand domain** — check that it can
  receive BEFORE submitting, or the confirmation link goes nowhere and the listing never
  activates. If it cannot, report those targets as blocked with the exact thing they wait on.

Target classes that already rank for the money queries, the facts to paste, and what each
usually demands: `references/earned-listings-outreach.md`.

## Fan-out shape when Max pastes a numbered playbook

When Max pastes an X article/thread with NUMBERED principles and says "use this for our sites", the expected shape is one workstream per numbered point, not one summary: dispatch N subagents in parallel, one per number, each told to (a) websearch the principle against primary sources with dates, (b) separate measured practice from vendor claim, (c) audit the LIVE sites (fetch pages; the `~/Desktop` repo tree is TCC-blocked for session shells — mark repo paths "verify when Desktop access is restored"), and (d) write one applied plan per property (titles, slugs, headings, exact copy, repo targets, effort, guardrail check, do-not-do list, honest measurement) into a numbered file in a shared folder. Then the parent does the job subagents cannot: reconcile CONFLICTS between workstreams (they will overlap — one will propose a page another proves already exists, one will propose a 5-page layer another scopes to zero new URLs), pick the build order, and deliver the merged plan. Never forward N unreconciled files as the answer.

Write the merged deliverable and email it to Max's personal Gmail: `gws gmail users messages send --params '{"userId":"me"}' --json '{"raw":"<base64url MIME>"}'` (build the MIME with attachments in Python, then verify with `messages get` that SENT plus every attachment landed).

## Hard rules

- **Ownership check FIRST.** "All our websites" ≠ every domain on Max's CF
  account. `southfloridaqigong.com` is a CLIENT site (Aleksandr Popov /
  feelingfree.space) — publish nothing without client sign-off; reviews there
  must be the client's real reviews.
- **Never fabricate reviews/ratings** (FTC + Trustpilot TOS; fatal for
  reputation-sensitive services). Build the page structure + JSON-LD slots,
  publish only real reviews with consent. Same rule as tantra trust.html.
- **Reddit pages must not fake Reddit content**: no invented usernames,
  threads, or quoted comments — paraphrase as "people commonly ask".
  Screenshotting real Reddit reviews to "add information gain" is banned outright
  (Reddit Developer Terms §4.2 requires a separate commercial agreement, the poster
  owns the copyright, Reddit is litigating this class of use, and Google's own
  guidance names a summary of others' content as the weak form).
- **Exact-title pages**: when the tactic requires a keyword as the LAST word
  of the <title> (e.g. "...Reddit"), the root layout's title template
  ("%s | Brand") breaks it. Use `title: { absolute: "..." }` with a manual
  Metadata object (alternates.canonical, openGraph, twitter, robots).
- Keep site tone rules intact (boundaries-first, no sexual-service framing,
  no fabricated names/schools/prices) — see tantrastudio-project skill.

## Source capture: Instagram reel transcripts

The main IG URL is login-walled (yt-dlp returns "empty media response" even
with `--cookies-from-browser`; page fetch returns a login wall with no caption
meta). WORKING METHOD — public embed endpoint without login:

```
https://www.instagram.com/reel/<shortcode>/embed/captioned/
```

Fetch with scrapling stealthy_fetch (extraction_type=markdown). Returns the
post caption — for talking-head creators the caption IS the spoken script.
Save the transcript to `manager/docs/` for reuse. Confirm via audio STT only
if exact wording matters (local LLM gateway has whisper).

## Page patterns (production-verified 2026-08-13)

### Reviews page
- Dedicated route (`/reviews` or `/reviews.html`), linked from trust/about and
  footer where possible.
- JSON-LD: WebPage + placeholder comments with the EXACT AggregateRating +
  Review schema to populate later (never emit fake ratings).
- Sections: how reviews are collected (opt-in, consent, first-name + last
  initial), review cards (empty-slot state), video reviews WITH full
  transcripts (with the "why" — search reads text), review policy (we keep
  honest/critical ones too), CTA.
- Wire into sitemap (core/static list), llms.txt Core pages.

### Reddit-suffix page
- Title = "<Keyword> & <Related Keyword> <City> Reddit" — NO brand suffix.
- Canonical + slug end in `-reddit` (e.g. `/blog/tantra-massage-studio-<city>-reddit`).
- BlogPosting or FAQPage JSON-LD; datePublished = today.
- Sections: "What people ask on Reddit about X in <place>" (paraphrased Q&A),
  keyword-difference section, vetting/how-to-pick, local red flags,
  "how <Brand> works there", FAQ, CTA.
- City pages reuse ALREADY-VERIFIED Unsplash images from existing city
  articles; omit hero images for cities with no verified photo.
- Wire blog index cards (tag "Reddit"), sitemap, llms.txt.

### City guide page (`site/blog/tantra-massage-<city>.html`)
- Built by copying an existing city page and replacing EVERY city-specific value:
title, meta description, canonical, OG + Twitter blocks, JSON-LD headline/
description/url/dates, the `post-meta` line, `h1`, `.lede`, hero image + alt, and
all body copy. Canonical and slug use the clean form with no `.html`.
- **Guardrail before reusing that pattern (see the fan-out ban above).** Google names
"creating separate content for every possible variation of how people might search" as
scaled content abuse, and"substantially similar pages" as doorway abuse. The test: if the
copy would still read true after find-and-replace of the city name, it does not ship.
Build a handful of pages with real local substance (2-4), never a city matrix, and prefer
the region-wide page when per-area evidence is thin. Page count is not the variable —
primary purpose and value density are; there is no documented numeric threshold.
- **Measure the city pages you already have before building another one.** Pull the GSC page rows for
every published city guide plus the hub, and count inlinks per page. A live cluster can look healthy in
the nav while one city carries most of the site's clicks, dozens of sibling city posts sit at 1-6
impressions each, and the event hub — in the sitemap, in every nav, behind hundreds of inlinks — earns
zero page rows, because it answers "where do you hold events" while the queries ask "<service> in
<city>", and its children carry no dates, venue, geo or `Event`/`Service` schema. In that state the next
move is depth on the pages Google already serves (answer block, price ranges, local proof, links to the
service page), not another city URL. Depth on the winner beats a wider matrix every time.
- **Triage before writing: the city may already be recognised with no page.** Grep
the app's city lists (concierge `CITIES`, matcher `KNOWN_CITIES`) before touching
anything. A city can be fully supported in code while having no content asset at
all, so the missing deliverable is the page, never a city-list edit. Do not "add
the city" to a list it is already in.
- **Four surfaces move together.** `site-tools/validate-site.py` fails the build
unless a blog file has all four: the page file (self-referencing canonical + exactly
one valid `BlogPosting` JSON-LD), a card in `site/blog/index.html`, a `<url>` entry
in `site/sitemap.xml` (clean URL, no `.html`), and an entry in `site/llms.txt`. A
page that exists on disk alone is not shipped.
- **Sourcing a hero for a NEW city.** The reuse rule above only covers cities that
already have a photo. For a new one, read real Unsplash photo IDs off the search
page with `web_extract` (grep `images.unsplash.com/photo-[0-9]+-[a-z0-9]+` out of
the returned markdown), confirm every candidate returns HTTP 200, then vision-check
the pick for a scenic, face-free frame (no presenter/talking-head, no baked-in
overlay text).
- **Anonymous brand.** Tantra Studio content never carries Max's personal name,
photo, or byline. A Medium companion for a city page uses a brand byline and brand
footer, never the personal "Max Petrusenko writes about..." bio, and it publishes
to the brand's account, not his personal Medium.
- Research lanes that work in parallel for a new city page: (1) keyword map +
Medium tag follower counts, (2) current traffic/AI-search tactics, (3) a local
evidence ledger with supported/attributed/unresolved labels, (4) the build/wiring
spec. Write only the claims the ledger supports; state unresolved facts as
unresolved rather than guessing.

## Execution playbook

1. Enumerate the real inventory first (see
   `references/llm-visibility-seo-2026-08-run.md` and
   `manager/docs/hosting-map.md` — 11 CF zones as of 2026-08-13).
2. Classify each property: own marketing site / product landing / client site /
   dead. Client sites → propose, don't publish. Dead/broken origins → fix
   before content (mindfoldsanctuary.com was CF 525).
3. Generate page content with parallel leaf subagents (proven for tantra: 3
   subagents × 4 cities each, template path + tone rules + verified image URLs
   in context; parent QA's forbidden words, titles, canonicals, JSON-LD).
4. Wire sitemap/llms/blog-index/validate gate per site; deploy per-site
   (static CF Pages → push triggers CI; Next.js → worktree clean-ship from
   main; live Coolify apps → deliberate rebuild, CLI may hang on main Mac).
5. Verify LIVE after deploy (curl the custom domain, not preview URLs;
   check title/canonical/sitemap/llms on the live host).

### Running a pasted N-point playbook as N parallel workstreams

Max's ask shape here is literal: "an agent per number in the article", each one searching
what the item actually means and producing SEPARATE plans per website, then a report by
email. Do it in this order.

1. **Capture the source verbatim to a file** (an X Article: `bird read <numeric-status-id>`;
   method + launcher fallback in `seo-geo-discovery-audit` §10). The agents read the file, so
   the playbook text never has to be re-pasted into six prompts.
2. **Fetch and save the live inventory of every target** (`sitemap.xml` → `<loc>` lines →
   `<site>-urls.txt`). A plan written against a remembered page list duplicates pages that
   already exist, and the saved list keeps sibling workstreams off each other's slugs.
3. **Write ONE shared context brief** from `templates/playbook-fanout-context-brief.md`:
   each property and its real live URL inventory, its never-negotiable honesty/reputation
   guardrails, the mandatory deliverable contract, and any known repo constraint. Every agent
   reads that file, so no agent needs sibling context and no two agents can decide the same
   question differently.
4. **One workstream per numbered item**, filename fixed up front (`plans/<NN>-<slug>.md`) so
   the compile step is mechanical. Deliverable contract per workstream: principle decoded with
   cited sources + dates AND an honest verdict; the per-site applied plan (titles, slugs,
   headings, exact copy blocks, repo targets, effort, guardrail check); a do-not-do list;
   honest measurement; numbered sources. A verdict WITHOUT the applied per-site version is a
   failed workstream — that is the shape Max rejects.
5. **Never let an agent invent site facts.** Hand it the URL inventory. When a repo tree is
   unreadable from the session's sandbox, tell agents to ground on live HTTP plus the layout
   documented in the brief and to mark every repo-path edit "verify path when Desktop access
   is restored" — an agent that pretends it opened the tree invents file paths. Repo targets
   are `PAGES` / `build/*.py` on the generated sites and `site/**` on the static ones.
6. **Compile, gate, and deliver out-of-band.** Reject any plan item that fails a property's
   guardrail before it reaches Max — the numbered item most likely to be misused is the one
   that generates near-duplicate page matrices, so carry the fan-out ban into every
   workstream's guardrail line. Deliver the compiled report by email to his personal Gmail
   (`gws gmail users messages send --params '{"userId":"me"}'`, base64 RFC822 body, markdown
   attached), and when he says not to reply in the thread the in-chat reply is ONE short ack
   line ("ok. On it") — no status updates, no plan summary in chat.

## Pitfalls

- `wrangler pages deployment list` output can be slow/empty; the decisive
  check is `curl` of the custom domain + grep for the marker.
- Subagent-written HTML must be scanned for forbidden words AND title/canonical
  shape — don't trust self-reports (verified clean both ways in the 2026-08 run).
- Deploying a Next.js new route: the ui:scan predeploy guard 404s against the
  still-old LIVE site (chicken-and-egg) — run `next-on-pages` + deploy script
  directly, skipping the guard, then push main to origin.

## References

- `references/ai-answer-citation-evidence.md` — the measured basis for AEO page
  decisions: citation share by page type, the policy quotes (scaled content, doorway,
  the fan-out warning, self-review ineligibility), the information-gain patent reality,
  Reddit exposure, comparative-advertising/defamation limits when naming rivals, and how
  to measure AI visibility honestly.
- `references/earned-listings-outreach.md` — the backlink/listing lane: priority targets that
  already rank for the money query, the facts block to paste, the stay-out list, and the
  per-target status shape (SUBMITTED / BLOCKED / NOT ALLOWED / PAID-ONLY).
- `references/llm-visibility-seo-2026-08-run.md` — per-site status, exact
  file paths, deploy recipes, and what happened on each property.
- `references/google-preferred-sources-rollout.md` — verified 2026-08-26
  rollout of Tactic 4 (Google Preferred Sources badge) on maxpetrusenko.com +
  tantrastudio.app: exact edits, deploy flow, curl verification markers.
- `templates/playbook-fanout-context-brief.md` — the shared context-brief skeleton for a
  numbered-playbook fan-out: fill it once, point every workstream agent at the file, and the
  guardrails, live inventories and deliverable contract stay identical across all of them.
