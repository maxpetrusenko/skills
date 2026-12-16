# Google Business Profile (the primary entity surface)

GBP is the highest-value listing a brand has, and its rules differ from an ordinary
directory. Everything below is from Google's own policy text — quote it, don't paraphrase it,
when reporting to Max.

## Read the LIVE profile before recommending anything

Never advise on a profile from a screenshot, an assumption, or what the site's own `/trust`
page claims. A brand that believes it has no profile can have one — unclaimed, mis-categorised,
and anchored to the wrong continent. Open the profile and read: primary category, every
service area, website, hours, verification state, and how many businesses sit on the same
Google account.

- The profile list is `business.google.com/u/<N>/locations`; the `/u/<N>/` slot and
  `?authuser=<N>` identify WHICH signed-in account owns it. On a browser profile with several
  accounts, ignoring that slot means reading the wrong account's businesses.
- A single account can hold several businesses, and reviewing them together is mandatory —
  see the suspension rule below.

## Categories

- The primary category must satisfy Google's "this business IS a ___" test and be literally
  true. For a consent-led bodywork / somatic practice the correct primary is
  `Massage therapist`; defensible secondaries include `Aromatherapy service`,
  `Reflexologist`, `Lymph drainage therapist`, `Craniosacral Therapy`,
  `Alternative medicine practitioner`, `Meditation instructor`.
- **Never a category that reads adult-adjacent.** `Erotic massage` exists as a real Google
  category and merchants report suspension after selecting it; also avoid
  `Adult entertainment club/store`, `Adult DVD store`, `Foot massage parlor`, `Gay sauna`.
  This is the category-level version of the brand-footer rule: the listing's neighbours are
  the hazard, and here the neighbour is a dropdown value.
- **Avoid venue categories while there are no premises** (`Spa`, `Massage spa`, `Day spa`,
  `Health spa`, `Medical spa`) — they contradict the "IS a" test and a hidden address.
- A wrong category is not cosmetic. It gates every surface downstream, and Google's own
  ad-copy previews generate industry-appropriate nonsense copy from it, which is a fast way to
  show Max the practical damage.

## Service areas

- **Countries and states are not valid service areas.** Google's text: "Do not add countries or
  states as a service area." Use the city / regency level. A country-level entry inside a review
  bundle is a strong candidate for why the whole bundle sits pending — check it before adding
  more areas on top.
- Indonesian regency names are already correct in Google's own English rendering
  (`Ubud, Gianyar Regency, Bali, Indonesia`). Do not "fix" a kabupaten-level value into a city.

## Location: the base address, not the hidden address, decides local ranking

Google measures local distance from where the business is BASED. A profile anchored to another
continent cannot rank in the target city regardless of category, description, or review work —
the no-storefront flag is not the limiting factor. Report this before proposing category or
content work, because it re-orders the whole plan: address first, everything else downstream.

## Verification

- **Methods are assigned, not chosen**: phone/text, email, live video call, postcard, video
  recording. Postcard "isn't available for all businesses", codes usually arrive within 14 days,
  expire after 30 days, and **editing the name, address or category — or requesting a replacement
  card — invalidates an outstanding mailed code.** So never edit around a verification in flight.
- **Instant verification lever: the website.** Verifying the domain in Search Console can verify
  the profile instantly. Check whether the domain is ALREADY a verified GSC property before
  scheduling a postcard — a `sc-domain:` property for the site means the lever is already armed.
- **Video verification is available to a service-area business with no storefront.** ≥30s, one
  unedited live in-app mobile take, no other people's faces, no ID/tax/bank documents. Must show
  operating-location landmarks/street signs (not empty land), tools/equipment, and proof of
  management matching the name on the profile. There is **no spoken-script requirement** — Google
  names its rejections (name not visible, no nearby area shown, missing proof of authorisation),
  not a narration rule.
- A postcard can technically be mailed to a third-party venue's address; that is exactly the
  conduct the eligibility rules forbid. Ineligible in Google's words: "a location that you don't
  own or have the authority to represent". Authorisation evidence Google accepts: business
  registration, business licence, tax certificate, or a utility bill matching the profile's name
  and address. Get the venue's permission in writing first.

## Suspension is account-wide — inventory the account before editing

"If a merchant's account is restricted, all Business Profiles associated with that account will
be suspended." So an unrelated, stale, or permanently-closed business sitting on the same
account shares the blast radius of any edit you make to the profile you care about.

Before aggressive edits: list every business on the account, and move unrelated ones to their
own Google Account. Treat this as a prerequisite step, not a cleanup task.

## Edit ordering

1. Resolve any PENDING edit in review before stacking a new one — the editor exposes CURRENT vs
   PENDING, and a stuck bundle can absorb or discard a follow-up change.
2. Fix invalid values inside the pending bundle first (a country-level service area).
3. Confirm no verification is in flight, then change the category.
4. Then the smaller fields: website scheme (`http` -> `https`), hours, description.
5. Verify each field by re-reading it after it saves, never by trusting the click.
