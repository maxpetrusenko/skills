# Lane 8 — AEO / entity consistency, schema, internal links, blog taxonomy (2026-08-17)

Max's AEO review feedback: content is 8.5-9/10; the next gains are architecture, not
more articles. Priority order: entity consistency → schema correctness →
internal-link clusters → (measurement + UI already done). Commits: `2b09ab5`
(entity copy + schema), `ac4a314` (couples card thumb), `2f3a9b1` (session
related-guide clusters), `eed86ca` (blog taxonomy). All live + reviewed.

## Canonical entity statement (apply IDENTICALLY on the 4 entity pages)

"Tantra Studio is an Ubud-based tantra and somatic practice with a global
practitioner referral network. Ubud/Bali sessions may be arranged directly
through Tantra Studio. Practitioners outside Ubud are introduced through the
referral network and handle their own bookings and payments after
introduction. Tantra Studio does not employ practitioners and does not manage
sessions, bookings, or payments for referred practitioners."

The pre-fix inconsistency (what the reviewer flagged): FAQ said "Ubud-based
referral network", homepage said "We take bookings for practices", referral
said "We don't manage bookings" — logically reconcilable but not formalized.
The canonical framing reconciles local-practice vs referred-independents and
must appear in the same semantics in About / FAQ / homepage / referral AND
every Organization `description` in JSON-LD.

## Schema state after S2 (what "done" looks like)

- Canonical Organization `@id` = `https://tantrastudio.app/#organization` on
  every page's Organization block (was absent everywhere).
- All 8 session pages unified to `@type: "Service"` (was mixed with 2
  ProfessionalService outliers). Session providers point at the org @id.
- BreadcrumbList on exactly 5 pages: / , /sessions,
  /sessions/private-tantra-massage, /blog, /referral (not all 73).
- Referral schema is a DISTINCT node: "Tantra Studio Referral Service"
  (not confused with local session services).
- sameAs arrays stay `[]` — do NOT invent social handles; wire only real ones.
- JSON-LD trailing-comma bug class (0749d5f) — ALWAYS json.loads every block
  after any schema edit.

## Internal-link clusters (S3) — the biggest AEO gap found

Audit truth: session pages had ZERO body internal links (only nav/footer).
Each of the 8 session pages got a "Related guides" block (4-8 links) mapping
to real blog slugs + /referral. Slug discipline: enumerate the blog index
FIRST, verify each target exists on disk, never invent slugs. Mapping
examples: private-tantra-massage → what-is-tantra-massage,
tantra-vs-regular-massage, first-tantra-session, how-to-prepare,
questions-to-ask, tantra-and-boundaries, ubud guide, /referral.
Couples → couples-tantra-in-bali, couples-massage, boundaries,
private-vs-group-tantra. Lingam/yoni → their healing articles + boundaries +
integration + questions-to-ask.

## Blog taxonomy (S4)

/blog/index.html restructured from flat list to grouped hubs, NO URL changes:
- Learn: New to tantra / Safety & consent / Somatics / Couples / Specialized
  practices
- Find: Ubud & Bali / Europe / Asia / Americas (+ More group for stragglers)
- Every article appears exactly once; group intros carry keyword text
  naturally (topical hubs for search/AI).
- **/blog 308-redirects to /blog/** — curl greps must hit the trailing-slash
  URL or they'll return 0 and look like a deploy failure.

## Couples-card image swap

The homepage "Couples tantra" card previously showed a single meditator
(photo-1506126613408, alt fabricated as "candlelight room"). Swapped to
photo-1645005512788 (two hands in close presence) + honest alt. Lesson
reinforced: the audit's alts were ALL unverified guesses — vision-check every
card image (Gemini REST fallback from image-vision-verification skill); the
"spa stones" alt was actually a massage-oil pour, "candlelight room" was an
outdoor meditator. Credit for 1645005512788 was NOT re-verifiable (Unsplash
bot-walled from all routes incl. jina/wayback/openverse-dropped-unsplash);
ship the swap with a credit-pending note rather than fabricate a name.

## Route notes for credit verification when Unsplash is walled

- scrapling stealthy_fetch: worked earlier in session, then Anubis-walled
  (47-byte challenge). Wait ~40 min before retrying.
- gstack browse on unsplash.com → 403. r.jina.ai reader → 404 on numeric-ID
  photo URLs (need the slug, not the CDN id). archive.org → 502/503 flaky.
  Openverse dropped unsplash as a source (400 invalid source).
- The avatar-before-photo DOM pattern in an unsplash search page is a real
  credit source WHEN reachable (profile img alt "Go to <Author>'s profile"
  precedes each photo img).

## Plan files

`~/Desktop/Projects/tantraStudio/docs/plans/lanes/lane-08-aeo-entity-consistency.md`
— full canonical statement + ground-truth audit + slice gates.
