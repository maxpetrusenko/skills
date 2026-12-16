---
name: travel-itinerary-operations
description: "Use when checking booked flights, terminals, dates, visas."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [travel, flights, itinerary, airports, transit, visa]
---

# Travel Itinerary Operations

Use this when Max asks about a **booked** trip: airline/terminal, confirmation code, arrival date, connection logistics, transit visa, or what to do at the airport. This is different from fare shopping.

## Workflow

1. **Start with source precedence.**
   - Primary source: the current ticket / boarding pass / airline reservation / official airport or immigration page.
   - User readback from the ticket beats summarized brain notes.
   - Brain/Gmail/session history are useful hints, not final proof when dates or legal entry rules are involved.

2. **Identify the itinerary shape.**
   - Route and dates.
   - Operating carrier for each leg, not just marketing carrier.
   - Confirmation / record locator codes by system: booking portal code, airline code, carrier-specific PNR.
   - Baggage-through status and whether all boarding passes are issued.

3. **Sanity-check time math for international trips.**
   - Flights crossing time zones/date lines frequently show `+1 day`, `+2 days`, or confusing local dates.
   - If a brain note or email summary says an arrival date that conflicts with the stated duration, calculate elapsed time using timezone-aware datetimes before answering.
   - If the math makes one date impossible, say so plainly and prefer the ticket/user-read source.

4. **Terminals: use official airport/airline directories.**
   - Airport terminal assignments are airport-specific and can change.
   - Answer at terminal/concourse level from official directories; gate-level truth is boarding pass / airport screens.
   - For connections, distinguish arrival terminal, check-in terminal, and departure terminal.

5. **Transit / visa checks: separate airside transit from entry.**
   - Ask/confirm passport nationality when visa rules matter.
   - Airside transit usually differs from entering the country to collect bags, self-transfer, overnight landside, or leave the airport.
   - Use official immigration/consular sources first; airline pages are supporting sources.
   - For Max, answer tactically: what to do at check-in, which signs to follow, what condition would trigger a visa/arrival-card requirement.

6. **Keep the answer short under travel pressure.**
   - Lead with the action: terminal, code, arrival date, or yes/no visa answer.
   - Then add one caveat if needed: “gate can change,” “only if you enter Taiwan,” “if bags are not checked through.”

## Verification prompts to ask or answer

- “Are bags checked through to the final destination?”
- “Do you already have the onward boarding pass?”
- “Are both flights on one ticket?”
- “Which passport are you traveling on?”
- “Are you staying airside, or do you need to collect bags / leave the airport?”

## Pitfalls

- Do not parrot brain summaries for flight arrival dates without duration sanity checks.
- Do not treat `+1 day` as final-trip arrival without checking which segment it annotates.
- Do not call a transit visa unnecessary if the traveler must enter the country for baggage, self-transfer, or landside overnight.
- Do not report a terminal as gate-level certainty. Terminals are planning info; gates are day-of-travel info.

## References

- `references/bali-tpe-transit-2026-08.md` — session note: MIA→LAX→TPE→DPS itinerary, date correction, terminal/code handling, and Taiwan transit/USA passport answer.
