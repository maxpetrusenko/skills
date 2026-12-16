# Tantra / Massage WhatsApp Booking Funnel

Captured from a 2026-05-01 read-only review of Tantra/massage WhatsApp threads and Tantra Studio code/site context.

## Verified context

- `wacli` review used read-only commands only; no send/sync/history mutation.
- Searches covered: tantra, massage, yoni, Ubud, booking, availability, July, team, practitioner, session.
- Approximate sample: 638 unique matching messages; 180 direct-chat matches; 59 direct conversations; 51 direct conversations with inbound client-side matches.
- `app.tantrastudio.app` currently shows a Google sign-in landing publicly. Public booking happens through generated offer links, not a generic public calendar page.
- Public offer link shape in Tantra Studio code: `/book?id=<offer-id>&token=<public-token>`.
- Offer page can show generated time slots and/or practitioner Google booking pages.
- Booking offer API shape in app/server code:
  - `GET /api/public/booking-offers/<id>?token=<token>`
  - `POST /api/public/booking-offers/<id>/choose`
- Public onboarding endpoint exists in app/server code: `POST /api/public/onboarding`, requiring intention and returning `bookingUrl` when an offer is created.
- Practitioner profiles include `bookingUrl`; calendars are Google Calendar backed.
- Seed/default practitioners in local code: Max Petrusenko and Lila N.; live teammates may differ. Do not invent teammate availability or names unless visible in current context or Max provided it.

## Client intent patterns

Clients commonly ask for:

- availability: today, tomorrow, specific windows, future month visits such as July;
- Ubud logistics, villa/mobile sessions, couple sessions;
- first-time tantra massage;
- yoni-focused work;
- nervous system release, lower-abdomen tension, relaxation, emotional opening;
- reassurance that this is not fake tantra, sex work, or escort-style service;
- male/female practitioner preference;
- practitioner background/photo/profile;
- price and session duration.

## What Max's replies usually do

- Acknowledge briefly.
- If Max is away from Bali, hand off to trusted Ubud team/practitioner.
- Ask for minimum booking details before full handoff.
- Frame the work as professional, somatic, consent-led bodywork; not sexual service.
- Ask practitioner gender preference early.
- For couples, explain one vs two practitioners when needed.
- Use named teammate handoff when known, e.g. Eugene, but do not imply they already accepted unless verified.

## Best funnel for future drafts

1. Acknowledge + optional delay apology.
2. Identify urgency/time window: preferred date/time, current location, Bali dates.
3. Identify format: solo/couple, studio/Ubud/in-villa if relevant.
4. Identify practitioner preference: male/female/no preference.
5. Identify intention only as much as needed: relaxation, first-time, yoni-focused, nervous system, couples connection, etc.
6. Give safety frame when sensitive: professional tantra/bodywork, clear boundaries and consent, not sexual service, can pause/stop.
7. Route to teammate or booking link:
   - If details are missing: ask 1-2 questions, not a full intake form.
   - If enough details are present: say a teammate/practitioner will reach out, or share the generated booking link if available.
8. For future-month leads, capture dates and route to calendar/teammate rather than vague "later".
9. After handoff: ask Max/team to check whether the teammate actually reached them.

## Minimum details before teammate handoff

Collect these when possible, but don't make the message heavy:

- preferred date/time or travel window;
- solo/couple;
- practitioner preference: male/female/no preference;
- broad intention or session type;
- location if relevant.

If the user wants the shortest possible reply, prioritize delay apology + team handoff + one missing detail.

## Short draft patterns

Delay + team handoff:

```text
Hey — sorry for the delay. Someone from my Ubud team will reach out and help you find a time 🙏
```

Delay + one useful question:

```text
Hey — sorry for the delay. Someone from my Ubud team can help with this. What dates are you in Bali?
```

Enough context, route to booking:

```text
Yes, we can help. Send me your preferred day/time and whether you prefer a male or female practitioner, and I’ll connect you with the right person in Ubud.
```

First-timer / nervous:

```text
Yes, first-timers are welcome. The session is slow and consent-led, with clear boundaries and space to pause anytime. If you send your preferred time and practitioner preference, I’ll connect you with the right person.
```

Yoni-focused:

```text
Yes, we can support yoni-focused work in a clear professional container. Consent and boundaries come first. Send your Bali dates and practitioner preference, and I’ll connect you with the right person.
```

Team coordination note for Eugene/teammate:

```text
Hey Eugene — can you reach out to this lead when you have a moment? They’re asking about a tantra/massage session in Ubud. I’ll send you their preferred dates if they reply.
```

## Pitfalls

- Do not immediately say "team will reach out" if basic details are needed and easy to ask.
- Do not overexplain tantra in the first reply unless the client is anxious or asks about boundaries.
- Do not share practitioner personal WhatsApp numbers by default.
- Do not say a teammate will do something if Max has not approved that handoff.
- Do not invent live calendar availability. Use generated booking links or ask Max/team to confirm.
- Avoid sexualized language; if client or teammate language becomes sexual, re-anchor to professional bodywork and boundaries.
