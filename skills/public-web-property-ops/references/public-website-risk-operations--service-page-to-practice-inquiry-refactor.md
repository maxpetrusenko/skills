# Service page → practice inquiry refactor

Session lesson: after removing location, prices, and explicit defensive disclaimers, a page can still read like a paid local service menu because of its structure, schema, CSS/JS names, and CTA mechanics.

## Research anchors

- Schema.org `ProfessionalService` is under `LocalBusiness`, and Schema.org notes the general type was deprecated/confusing with `Service`. For travel/visa-sensitive posture, prefer `WebPage`, `Person`, `Organization`, `AboutPage`, or other non-local/non-offer schema unless there is a legally safe registered local business footprint.
- Tantra Nectar / Satyarthi public framing leans on “spiritual science,” teachings, programs, retreats, training, lineage, and practice — useful as a reputation-preserving model.
- Practitioner marketplaces such as Heallist explicitly say “book virtual and in-person services,” “list your services,” scheduling, payments, and service catalogs. That is the commercial-service posture to avoid when the goal is not advertising local work.

## Signals that still look commercial after obvious cleanup

Search not only visible copy but code identifiers and schema for:

`ProfessionalService|LocalBusiness|areaServed|services|Service|service|bodywork|energy therapy|Text for availability|Availability by request|price|booking|Book|book|reserve|legal/logistical|selected-service`

Also scan the original risk terms:

`Ubud|Bali|Indonesia|Rp|$111|$222|$333|same-day|mobile|villa|available now`

## Refactor pattern

- Schema:
  - Replace `ProfessionalService`/`LocalBusiness` with `WebPage` or `Person`-centric schema.
  - Remove `areaServed`, `address`, `geo`, `priceRange`, `openingHours`, `makesOffer`, and exact service offers unless intentionally safe.
- Structure:
  - `#services` → `#practice` or `#pathways`
  - “Offerings” → “Practice pathways”
  - “Booking” → “Inquiry”
  - “Service selected” → “Practice focus selected”
- CTAs:
  - “Book / Reserve / Text for availability” → “Start an inquiry,” “Send inquiry,” “Explore fit”
  - Avoid card-level “availability” buttons that still imply a service menu.
- Price slots:
  - Do not leave `.price` components filled with “Availability by request.” Rename the class and semantics to `practice-note`, `format-note`, etc.
  - Replace visible copy with “Format discussed privately” or “Fit discussed privately.”
- Modality copy:
  - “bodywork” → “somatic practice,” “somatic attention,” or “contact-based practice” depending on accuracy.
  - “energy therapy” → “energy work,” “energetic attunement,” or “somatic embodiment practice.”
- JS/CSS/internal identifiers:
  - Rename helper functions and classes too; crawlers, diffs, and future maintainers read them.
  - Example: `scrollToServices` → `scrollToPractice`, `scrollToBooking` → `scrollToInquiry`, `bookService` → `selectPractice`, `selected-service` → `selected-inquiry`.

## Verification

Run source and rendered-page scans for both semantic/local-risk terms and service-menu residue. A clean result should not contain the scanned words except intentional unrelated content.

HTML-only static pages can be verified with a simple parser plus local HTTP render; Next app pages still need build/test separately.
