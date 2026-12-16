# Location handling and practitioner matching

## Location is permissive by design

- Any city a visitor names is valid. Never gate, reject, or loop on a location because it is absent from `CITIES` (website-concierge extraction) or `KNOWN_CITIES` (matcher heuristic). Those lists only help pull a clean token out of free text.
- No practitioner in the named city is a supply problem, not an intake error: take the inquiry and route it. The referral service is explicitly global.
- Capture the **city**, not a part of it or a descriptive fragment ("Ubud" not "the north part of Ubud", never "a villa near the rice terraces").

## How a practitioner is matched to a city

- `src/rotation.js` `findPractitionersForMatch(activePractitioners, { location, service })` filters by **substring** match against each practitioner's own record: `p.data.location.city.includes(locToken) || p.data.location.country.includes(locToken)`. An empty location token matches everyone (global).
- Practitioner city is **freeform**, set during onboarding: the `q1_location` answer is split on comma into `city = parts[0]`, `country = parts[1]`.
- `src/client-match.js` `extractClientMatch(text)` pulls the location from the client's raw message: an `in|at|here in|here at <place>` segment first, then a `KNOWN_CITIES` / `KNOWN_COUNTRIES` scan. It runs on the raw inbound text, independent of the stored intake profile.
- `src/client-match.js` `KNOWN_CITIES` is broader than the concierge `CITIES` list (includes e.g. Seminyak, Jimbaran, Koh Samui, Pai, Krabi). Two different lists, two different jobs: keep them straight.

## Consequence: "add a supported city" is data, not code

- To make a city matchable, register the practitioner with that `location.city` (and country) — via the teacher-onboarding lane or `store.updatePractitionerLocation(id, { city, country })`.
- Do NOT expect editing `CITIES` / `KNOWN_CITIES` to enable matching. Those lists do not gate it; only the practitioner record does.

## Site asset for a city

- Each city gets `site/blog/tantra-massage-<city>.html`, modelled on an existing city page (e.g. `tantra-massage-koh-phangan.html`), plus a `-reddit` variant `site/blog/tantra-massage-studio-<city>-reddit.html`.
- Wire each new page into three places: the `blog/index.html` card grid, a `sitemap.xml` `<url>` entry, and the `llms.txt` `## Blog` list.
- Deploy and verify on the custom domain `tantrastudio.app` (grep the live page), not a preview alias. See the `llm-visibility-seo-pages` skill for the page-build tactics (JSON-LD, reddit-suffix title/slug shape, reviews page).
