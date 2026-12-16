---
name: travel-itinerary-lookup
description: "Use for booked flight airline/terminal/gate lookup."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [travel, flights, itinerary, airport, terminal, gmail, brain]
---

# Travel Itinerary Lookup

## Trigger

Use when Max asks for booked-flight logistics: “which airline today?”, “what terminal?”, “what gate?”, “when do I leave?”, “check my Gmail/brain for the flight”, “which airport do I go to?”, or similar. This is post-booking operational lookup, not fare shopping; for buy/wait or deal quality use `travel-flight-deal-check`.

## Default workflow

1. **Establish today/timezone.** Use live system time; do not infer “today” from stale notes.
2. **Recover the itinerary from the most authoritative private source available.**
   - If Max says “check brain”, query brain for the destination/date/route and read the top concrete travel pages or rollout summaries.
   - If Gmail is available, search a tight date window first: `flight`, `itinerary`, `boarding`, `check-in`, `terminal`, airline names, airport codes, destination name, and known subject fragments.
   - Read metadata/snippets before bodies; open full bodies or attachments only when needed for flight numbers/times. Avoid printing confirmation codes, passport/contact details, or raw email bodies.
   - Calendar/travel-app pages can corroborate, but source PDFs, airline/booking emails, and boarding passes beat summaries.
3. **Verify current terminal/check-in facts separately.** Gmail/brain identifies the booked route; airport/airline sources identify current terminal conventions.
   - Prefer official airport airline directories, airline flight-status pages, boarding-pass text, or airport day-of departures.
   - Distinguish check-in terminal, departure terminal/concourse, arrival terminal, baggage claim, and gate. Gates are day-of operational truth and can change.
   - For connections, check both the inbound airline/arrival terminal and outbound airline/departure terminal; note airside transfer caveats if relevant.
4. **Use logged-in browser access carefully.** If CLI/email access is unavailable and a logged-in browser is the only path, load/use `logged-in-browser-automation`; stop at login/2FA/password prompts. If you temporarily repurpose a user tab, restore its original URL before finalizing.
5. **Answer for action first.** Lead with the immediate instruction: “Go to Terminal/Concourse X for Airline Y.” Then include a compact leg table, evidence, and uncertainties.

## Good answer shape

```text
Go to <airport terminal/concourse> for <airline>.

| Leg | Airline | Terminal / action |
|---|---|---|
| MIA → LAX | Delta | MIA Concourse H / South Terminal; verify gate in Delta app |

Evidence: brain/Gmail/source PDF identified the route; official airport directory confirms airline terminal. Gate not verified / check boarding pass.
```

## Pitfalls

- Do not say Gmail was checked live if it hit auth, marketing, CAPTCHA, or a login wall. Say exactly what was and was not verified.
- Do not harden a historical terminal note into a day-of fact. Airport directories and airline apps can change; boarding pass/app wins for gate.
- Do not conflate airport names, terminals, and concourses. “South Terminal / Concourse H” is different from “Terminal H” if the airport uses concourse naming.
- Do not expose confirmation codes or personal travel-document details unless Max explicitly needs them.
- If multiple same-day trips or passengers are plausible, ask a narrow clarifying question; otherwise act on the most recent/strongest itinerary evidence.

## References

- `references/bali-2026-terminal-lookup-2026-08-11.md` — session note: MIA → LAX → TPE → DPS lookup pattern, official terminal checks, and compact report format.
