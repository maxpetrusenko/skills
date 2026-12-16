# Re-index / Discover mode — tantra.studio relaunch (2026-08)

Session that produced this: Max's tantra/somatic practice (Presence Atelier)
moved from a de-indexed old site to a NEW indexed site at tantra.studio.

## The correction that mattered

The location-sensitive audit posture says: remove local-work signals
(Bali/Ubud, prices, booking CTAs, LocalBusiness schema), go "by request",
de-index. That is only HALF the story. For a NEW site the user often wants the
OPPOSITE: to be FOUND. The old page

`maxpetrusenko.com/tantra-massage-ubud` — "Tantric Massage Ubud, Bali | Tantra
Sessions with Max Petrusenko", "serving Ubud and Gianyar Regency", "Available
Now"

was the traffic engine — "that's how people found me." The user wanted that
indexing equity CARRIED to the new domain, not erased. Over-applying the scrub
posture to a discoverability site makes you rebuild the keyword/content
strategy from scratch after the user pushes back ("tell me what i want
precisely. i think you misunderstanding me").

## The fork to ask BEFORE building a new site for a previously-scrubbed service

- `de-index / hide` — remove keywords, region names, booking CTAs, LocalBusiness
  schema; by-request posture; not in sitemap. Right when the goal is to reduce
  local-work exposure.
- `re-index / discover` — the site must RANK for the search terms that worked.
  Keep the keyword strategy (can be global/modality-wide instead of
  city+service combos), use `ProfessionalService`/`WebPage` schema with
  region-only location, 301 the old indexed pages to the new site so equity
  follows, and point canonical/sitemap at the LIVE url so GSC indexes now.

## What worked for the re-index launch

1. New static hub on CF Pages (home / approach / modalities / research /
   referral / faq / about / inquiry / privacy + 404, robots, sitemap, llms.txt).
   Schema: `ProfessionalService` with `areaServed: Global` + Person founder +
   FAQPage — not LocalBusiness with coordinates.
2. `_redirects` wildcard 301 on the OLD Pages project:
   `/* https://tantra-studio.pages.dev/ 301` — old atelier domain became a
   permanent 301 to the new site (verified `curl -sIL` ends 200).
3. Canonical + sitemap pointed at the live pages.dev url BEFORE the custom
   domain was registered, so GSC indexing isn't blocked on the future domain.
4. Contact change tracked in a single `rebrand-map.js` (old wa.me number →
   new wa.me number, old display → new display, old site root → new root) so
   string swaps across repos stay consistent.
5. Forbidden-signal scan on the new site: Bali/Ubud/Rp/old-number/LocalBusiness
   all zero; the only "happy-endings" hits were intentional negative-definition
   copy ("this is not a sexual service") — safe posture preserved while still
   ranking.

## Business context (kept in brain page shared/projects/tantra-studio.md)

- Umbrella brand: Presence Atelier. Entity arch: umbrella company → referral LLC
  (Wyoming). Global referral service (somatics, tantra, massage connection,
  NLP, bodywork, energy work). No money handling in MVP, no tracking in MVP;
  referral attribution (ref codes/UTM) reserved for later.
- Contact moved to +1 (954) 275 9666 (Tello, WhatsApp agent intake); old
  +1 786 543-6688 retired.
