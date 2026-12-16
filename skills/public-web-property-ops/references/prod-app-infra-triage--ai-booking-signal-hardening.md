# AI booking signal hardening

Use when a public site or concierge starts implying appointment slots, holds, or bookings that are not actually available.

## Root-cause signals

Look beyond visible page copy. AI assistants may infer bookability from:

- `ScheduleAction` JSON-LD
- `Reservation` objects connected to a service
- `Offer` objects with availability fields
- CTA text like `Book`, `Text for availability`, `See openings`, `Choose a time`
- URL-encoded WhatsApp templates containing `book a session`, `Preferred day/time`, or `availability`
- concierge/system prompts that say `booking path`, `calendar`, `openings`, `slots`, `holds`, or `availability must be confirmed`
- tool blocks/forms named `calendar`, `slots`, `See openings`, `Open shared calendar`, or `next openings`
- environment-driven calendar URLs such as `SOMATIC_CALENDAR_URL` that can re-enable scheduling even after page copy is changed

## Hardening pattern

1. Remove rendered `ScheduleAction` JSON-LD from affected pages.
2. Remove or disable `ScheduleAction` support in the shared `JsonLd` component/type map so it cannot be reintroduced silently.
3. Keep any deprecated generator returning a non-action `WebPage` payload, or delete it if all imports are gone.
4. Rewrite public CTAs from booking/availability to inquiry/waitlist language.
5. Rewrite URL-encoded WhatsApp templates so they do not ask for preferred day/time.
6. Patch concierge/system prompts: explicitly state the practice is paused, no calendar slots are open, and the assistant must not offer times, holds, or bookable actions.
7. Patch concierge tool builders: remove calendar blocks even when a calendar env var exists; rename forms from `See openings` to `Send inquiry`; use success text that says no slots are open.
8. Scan generated output and live URLs for both visible and machine-readable residues.
9. Test the live concierge API with a booking-intent prompt and verify it refuses slots and returns no calendar/openings tool block.

## Verification needles

Scan source, built output, and live HTML for:

- `ScheduleAction`
- `Choose a session time`
- `Hold selected time`
- `Offer status`
- `Text for availability`
- `book%20a%20session`
- `Preferred%20day%2Ftime`
- `See openings`
- `next openings`
- `Open shared calendar`
- `current availability`

For live API verification, send a booking-intent prompt to the concierge endpoint from a somatic/spirituality context and inspect both message text and returned tool blocks. The desired answer shape is: paused/no open slots/future-fit inquiry only; no concrete times and no calendar block.
