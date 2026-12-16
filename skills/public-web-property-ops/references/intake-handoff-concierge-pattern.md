# Intake handoff concierge pattern

Use this pattern when a sensitive personal/service site needs to preserve reputation and inbound lead quality without publicly advertising local work, prices, or direct booking in a jurisdiction where availability could create immigration/licensing/regulatory exposure.

## Problem

A public AI concierge or intake form can quietly preserve the same risky commercial signal that visible page copy removed. If the assistant offers calendar slots, quotes prices, names a local studio, says “book in Bali/Ubud,” or exposes booking schema/actions, the site still reads as active local work.

## Safer target shape

- AI concierge is an intake filter, not a booking agent.
- It gathers future-fit context:
  - current location / where the person is asking from
  - desired timing
  - intention or modality fit
  - expectations / boundaries / support needed
  - contact method
- It explicitly avoids calendar commitment, pricing, and confirmed availability.
- It returns a human handoff channel, often a WhatsApp `wa.me` template URL, with neutral language like:
  - “I’d like to ask about future availability.”
  - “I’m exploring whether this practice is a fit.”
  - “No booking is confirmed by this form.”
- It avoids “book my [location] session,” “reserve,” “appointment confirmed,” “available now,” “private studio in X,” or “local sessions in X.”

## Implementation checklist

1. Search both code and content for booking residue:
   - `book`, `booking`, `calendar`, `appointment`, `reserve`, `slots`, `price`, `package`, `LocalBusiness`, `ProfessionalService`, `ScheduleAction`, `Offer`, `areaServed`, location+service pairs.
2. Patch server prompts and system context, not only UI copy:
   - remove pricing from AI context
   - state that sessions are paused / by request / future-fit only when true
   - disable or remove calendar tools from model-accessible tool lists
3. Patch form/API behavior:
   - return `nextStep: "handoff"` or equivalent instead of booking state
   - generate deterministic WhatsApp/SMS/email handoff text
   - include enough context for Max/Hermes to triage without public database storage
4. Patch UI language:
   - `Book` -> `Start inquiry`, `Explore fit`, `Prepare WhatsApp handoff`
   - `calendar` -> `timing preference`
   - `massage/session menu` -> `practice / somatic inquiry`
5. Patch schema:
   - remove `ScheduleAction`, `Offer`, `LocalBusiness`/`ProfessionalService`, `priceRange`, coordinates, and address-like fields unless the local business posture is intentional
   - prefer `WebPage`, `Person`, or `Organization` around reputation pages
6. Verify the public endpoint:
   - POST a sample intake and confirm response produces a neutral handoff URL/text
   - confirm no pricing, booking confirmation, or local-availability claim is present

## Good final posture

The site can still say the practitioner has a Tantra-informed or somatic lineage/reputation. What changes is the commercial local-availability claim: no public pricing, no direct calendar, no location-specific service page, no booking schema, no “working in Bali” wording. Interested people can privately ask about fit and availability through WhatsApp or another human channel.
