# Bali terminal lookup — 2026-08-11

Session-specific note for `travel-itinerary-lookup`.

## User request

Max asked: “Flight. Which airlines today for me and terminal. Check brain and gmail.”

## Working pattern

1. Check live local date/time first so “today” is grounded.
2. Query brain for concrete itinerary evidence before searching broadly.
3. Try Gmail, but label the layer honestly: if Gmail is unavailable or hits a login wall, do **not** claim live Gmail verification.
4. Use the recovered itinerary only to identify the booked route and airlines.
5. Verify terminal/check-in facts from current airport/airline sources.
6. Answer with the immediate airport instruction first, then a leg table, then evidence/uncertainty.

## Itinerary evidence recovered

Brain/rollout summaries had the booked Bali itinerary:

- Outbound: `MIA → LAX → TPE → DPS` on 2026-08-11.
- First leg: Delta-operated Miami to Los Angeles.
- Follow-on legs: China Airlines via Taipei to Denpasar-Bali.
- Prior browser-Gmail verification in brain had Capital One itinerary email subject: `View your flight details for your Denpasar-Bali trip`.
- Arrival at DPS noted as Wed 2026-08-12 2:35 PM local.

Sensitive confirmation codes were intentionally not retained here.

## Terminal verification captured

- MIA official airline directory: Delta Airlines (`DL`) check-in location `H`, counters `430-441`, domestic baggage claim `4 thru 5`, door `22`. User-facing shorthand: **MIA South Terminal / Concourse H for Delta**.
- LAX official airline list: China Airlines (`CI`) uses **Terminal B / Tom Bradley**. Delta at LAX listed around Terminal 3/check-in with Terminal 2 departure note, so a Delta-arrival → China-Airlines-departure connection should be treated as a terminal transfer and checked on day-of signage/app.
- TPE source available in-session was non-official but current: China Airlines operates in both Terminal 1 and Terminal 2. Brain lounge note from the earlier itinerary research said North America China Airlines legs use T2 while the Bali leg uses T1. Treat this as planning guidance; boarding pass/airport screens win.
- DPS source extraction did not yield useful official terminal detail; report “international terminal” only if route context supports it and avoid overclaiming.

## Report shape used

Lead:

> Go to MIA South Terminal / Concourse H for Delta.

Then table:

| Leg | Airline | Terminal / where to go |
|---|---|---|
| MIA → LAX | Delta Air Lines | MIA Concourse H / South Terminal |
| LAX → TPE | China Airlines | LAX Terminal B / Tom Bradley |
| TPE → DPS | China Airlines | TPE T1/T2 caveat; verify boarding pass/screens |
| Arrive DPS | China Airlines | International terminal |

Close with evidence and a caveat that gates can change and boarding pass/app is gate truth.
