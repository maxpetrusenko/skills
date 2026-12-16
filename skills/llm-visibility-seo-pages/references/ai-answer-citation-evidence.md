# AI answer citation evidence

What earns citations in AI answer surfaces, what does not, and the policy walls around
the tactics people sell. Use this before committing a site to an AEO page program.

## The datasets (all vendor-produced; methodology stated, none peer-reviewed)

| Source | Scale |
|---|---|
| Wix AI Search Lab, "content types most cited by LLMs" (2026-03-23) | 75,000 AI answers, 1,056,727 citations, ChatGPT + Google AI Mode + Perplexity |
| LLM Pulse, shopping-query citation study (2026) | 391,073 citations to 1,468 non-branded US shopping queries, Apr-Jul 2026 |
| Position Digital AI Overview citation analysis (2026-08) | 857 citations / 321 unique URLs hand-captured, 92 runs, 31 keywords |
| Digital Applied / thestacc (2026-07-10) | 1,000 AI Overviews, 4,243 cited URLs vs ~50,000 same-query controls |
| Seer Interactive v3 (2026-04) | 5.47M queries, 2.43B impressions, 53 brands |
| arXiv GEO-16 (2509.10762, 2025-09-13) | 70 prompts, 1,702 citations, 1,100 URLs — the only non-vendor study; observational, English, B2B SaaS |

Convergence across independent vendor datasets is the reason to trust the direction;
the numbers are not peer-reviewed and query sets are largely undisclosed.

## Citation share by page type (commercial intent)

| Page type | Share |
|---|---|
| Listicle | 40.86% — of which **80.9% third-party, 19.1% self-published** |
| Article | 6.15% |
| Category page | 12.42% |
| Product page | 7.14% (product + category ≈ 25% combined) |
| Product alternatives / comparison | **under 3% overall; 1.9% of commercial-intent AIO citations** |

Also measured: **64.7% of AI shopping citations go to brand/manufacturer/long-tail sites**,
11.3% Google properties, 10.4% Reddit + YouTube, 7.4% review media, 2.9% major
retailers. Commercial-intent queries get the SHORTEST citation lists (avg 3.1 sources),
skewing to large editorial brands and 0-1 brand sites — the hardest to break into.

Implication: your own service/product/category pages are the highest-yield and
lowest-risk surface; third-party listicle inclusion is the second; versus/alternatives
pages are the weakest of the five formats the playbook sells.

## Policy walls (quote these, not a blog's summary)

**Scaled content abuse** (Google spam policies, updated 2026-08-28): *"many pages are
generated for the primary purpose of manipulating search rankings and not helping users …
no matter how it's created"*, examples including generating many pages without adding
value and *"stitching or combining content from different web pages without adding value"*.

**Doorway abuse**: *"creating substantially similar pages that are closer to search
results than a clearly defined, browseable hierarchy."*

**The fan-out warning — the one that governs city/area page programs.** On 2026-05-15
Google extended the spam policies to generative AI responses and wrote: *"While it might
be tempting to create separate content for every possible variation of how people might
search (for example, by focusing on other queries that people have asked, or fan-out
queries), doing so primarily to manipulate rankings or generative AI responses in Google
Search violates Google's scaled content abuse spam policy … a high quantity of pages
doesn't make a website higher quality or more relevant to users."*

There is **no documented numeric threshold** anywhere in Google's documentation. The test
is primary purpose (manipulation vs users) times value density per page. Twenty thin
templated pages violate it; two hundred substantive, differentiated pages do not.

**Self-review ineligibility** (review snippet docs): for LocalBusiness/Organization, *"if
the entity that's being reviewed controls the reviews about itself, their pages … are
ineligible for star review feature"*, ratings *"must be sourced directly from users"*, and
*"don't rely on human editors to create, curate, or compile ratings information"*. A
self-ranked "best X in [city]" listicle cannot be dressed with review markup either.

**Retired rich results:** FAQ rich results stopped appearing 2026-05-07 and the
documentation was removed (the doc URL now redirects to `/search/updates`); HowTo went in
September 2023. Both types remain valid schema.org, so they can aid machine reading, but
neither renders — never plan a visible win around them.

## "Information gain" — real patent, wrong lesson

US 12,013,887 B2 (granted 2024-06-18), abstract: *"An information gain score for a given
document is indicative of additional information that is included in the document beyond
information contained in documents that were previously viewed by the user."* Claim 1
describes serving a most-relevant document, then *"receiving a request from the user for
additional information related to the topic"* and re-ranking the rest by information gain.

It is a per-user, per-session re-ranking and fact-deduplication mechanism — not a
site-wide authority score — and there is no confirmation it shipped.

Google's own words carry the usable version (AI optimization guide, 2026-05-15):
*"a first-hand review provides a unique perspective based on personal experience, whereas
a summary of existing content simply restates information already available elsewhere"*,
and it contrasts *commodity content* ("7 Tips for First-Time Homebuyers", based on common
knowledge) with *non-commodity content* that carries unique expert or experienced takes.

So the work is first-party substance — real testing, real numbers, real experience — not
aggregating other people's text.

## Reddit content: the tactic with actual liability

- **Reddit Developer Terms §4.2**: no commercial use of Reddit Services/Data, no monetizing
  any portion "whether directly or indirectly, including from any data derived from the
  foregoing" — commercial use requires a separate agreement.
- **Data API Terms**: no rights to User Content beyond the approved use case, with a
  removal-on-request obligation and a deletion duty.
- **Copyright sits with the poster**, not Reddit, so a Reddit licence would not clear
  republishing a commenter's words; a screenshot is a reproduction.
- Reddit blocks non-licensing crawlers in robots.txt and has litigated this class of use.
- Screenshots are images: they contribute nothing to retrieval or semantic dedup, so the
  claimed ranking mechanism does not exist either.
- Republishing identifiable usernames/commentary also pulls in GDPR when EU/UK visitors are
  in scope, and Google runs a demotion policy for exploitative personal-info practices.

## Naming competitors (measured in the tantra/somatic niche)

Not one comparison page observed in the niche names a rival business — every one is
modality-vs-modality. The directories that do name people are third-party publishers or
unranked alphabetical lists. Exposure vectors if an operator names rivals:

- **Indonesia:** ITE Law Art 27A with penalty under Art 45 (up to 2 years / IDR 400m,
  complaint-based), plus KUHP Arts 433-439 from Jan 2026; truth is not always a complete
  defence.
- **US:** Lanham Act 15 U.S.C. §1125(a)(1)(B) — false or misleading statements about
  "another person's" services in commercial advertising.
- **EU/France:** Directive 2006/114/EC Art 4 — comparative advertising must not be
  misleading and must not discredit or denigrate a competitor's goods, services *or
  circumstances*. In an intimacy-adjacent niche, implying a named practitioner is unsafe
  or "fake" is a denigration-of-circumstances claim.
- **Indonesian consumer law:** UU 8/1999 Art 9-10 prohibits advertising services falsely or
  misleadingly, including claims about usefulness — which is what a self-ranked "best"
  page asserts.

The asymmetry that decides it: a named individual can complain to the host, the registrar,
regulators or a court and can point to staff, premises and reviews; an anonymous brand
carries the whole grievance with no standing to be believed.

## Measuring AI visibility honestly

- **GSC generative-AI report: impressions only, no query dimension.** It cannot support a
  query-level claim, so never quote it as one.
- **Bing AI Performance** exposes grounding queries and citations — the closest thing to a
  query-level signal.
- **Log-based AI referrer segmentation** (ChatGPT/Perplexity/Copilot referrers) is the only
  first-party attribution available.
- **Fixed prompt panel**, run 3-5 times per prompt, reported as ranges — AI answers are
  probabilistic, so a single run is not a measurement.
- Say plainly that "AI revenue" cannot be isolated today rather than presenting a point
  estimate.

## Verdict on the five playbook page types

| Page type | Verdict | Why |
|---|---|---|
| Best-of listicle ranking ourselves #1 | AVOID | self-controlled review content ineligible; scaled-content/doorway definitions; consumer-law usefulness claims |
| Versus / comparison | ADOPT, modality-level only | every in-niche example compares categories and names no rival |
| "[Brand] alternatives" | ADAPT | literal query space is junk-filled; reframe as "how to choose / what else exists" |
| "[Brand] reviews" | ADAPT strictly or AVOID | review a third party with real markup, or publish unmarked sourced quotes with consent; with zero reviews, publish nothing |
| Service + use-case pages | ADOPT | the use-case wording that survives is explicit non-claiming ("isn't a treatment, we don't diagnose, treat or claim to cure any condition") |

Gaps the research found unclaimed in this niche, both better fits for an anonymous brand
than any listicle: a **published referral/verification methodology** (how listings are
vetted, applied identically to our own), and an explicit **"what we do not do"** page.
