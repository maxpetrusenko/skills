---
name: airbnb-host-operations
description: |
  Use when changing Max's Airbnb calendar or nightly prices.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [airbnb, vacation-rental, pricing, calendar, fort-lauderdale, hosting]
    related_skills: [logged-in-browser-automation, florida-vacation-rental-tax-filing, secure-secrets, macos-screenshot-ocr]
---

# Airbnb host operations (Max's Fort Lauderdale rental)

Listing: `Ancient Oak Family Retreat · Near FLL & Las Olas`, room id `1164816770860001711`,
host account `max.petrusenko@gmail.com`, property 917 SW 18th Ct, Fort Lauderdale FL 33315.
Seasonal demand is real: the house rents in long holiday and event blocks.

Airbnb has no host-facing API for calendar or pricing. Every change is a UI edit against a
live logged-in host session, so the access lane is step 1 and everything else waits on it.

## 1. Find a live host session before building anything

Probe both hosts read-only first (cheap, no UI side effects). Copy the cookie DB out of the
running browser and query it; run the probe on the mini via `scp` + `ssh` (an inline heredoc
with nested quotes gets mangled into a syntax error on a remote shell):

```python
# per Chrome/Brave profile: Network/Cookies, else Cookies
c.execute("select host_key,name,length(encrypted_value) from cookies where host_key like '%airbnb%'")
```

Non-empty `sid` / `uid` rows for `.airbnb.com` = authenticated host session. A profile with
only guest cookies (`_aat`, `_vid_t`, `li`, `datadome`) is NOT logged in.
Zero rows do not prove logout on the mini (session cookies can live in memory) — confirm by
enumerating the browser's actual tabs, not by the DB alone.

No session -> hand Max the login instead of hunting credentials:

```bash
ssh maxiclaw 'open -a "Google Chrome" "https://www.airbnb.com/login?redirect_url=%2Fhosting"'
```

Then enumerate windows/tabs with an AppleScript file (`osascript /tmp/tabs.applescript`) to
prove the tab landed. Plain `open <url>` may not create the tab at all. Leave the page open,
tell Max to sign in, and drive the resulting session with the AX/JXA lane from
`logged-in-browser-automation`.

Secrets: `bw status` locked and no airbnb item = the credential lane is Bitwarden Agent Access
(`aac run`, Max approves each request) or Max typing it himself. Never type his password, and
never drive a login with a Chrome-for-Testing/headless profile — Airbnb ships datadome and
challenges those.

## 2. Read the real state from the host calendar

- `airbnb.com/hosting/calendar` is the source of truth for both availability and nightly price.
- The guest-facing listing page does NOT carry per-date prices: the SSR `data-deferred-state`
  JSON has no nightly values and `/api/v2/calendar_months` returns `route_not_found`. Verify once
  if asked, then stop spending calls on it.
- Greyed / struck-through cells mean not bookable. "Open dates X-Y" therefore means two separate
  things — make the nights bookable AND price them — so check availability independently of price.
- A range Max selects in the app can already be priced end to end. Read the live calendar before
  assuming work is missing; often only the un-screenshotted head of the range is unset.

## 3. Read prices out of Max's phone screenshot

He answers pricing questions with an app screenshot dropped as a path in an out-of-band message;
the vision pass is evidence, not gospel.

1. `sips -g pixelWidth -g pixelHeight <img>` for dimensions, then crop per calendar block:
   `sips -c <height> <width> --cropOffset <y> <x> in.png --out out.png`.
2. Ask for one block per call: "date = $price, row by row", and flag cells hidden under the
   floating range pill / bottom sheet as unreadable rather than guessing them.
3. Cross-check the block reads against the full-image pass. When they disagree, crop tighter and
   re-ask; do not adopt whichever read came first (a full pass invented a whole Jan row that a
   crop showed as empty tiles, and dropped real prices hidden under the pill).

## 4. Pricing conventions Max uses

- Smart Pricing with a floor and a ceiling (read the live band; it has run around $199–$365) plus
  weekly/monthly discounts — not flat rates. Respect the stated ceiling: clip any night that
  exceeds it, or tell him the ceiling is being crossed.
- Holiday ladder shape: Dec 24 is the anchor night, the rate climbs in roughly $5/night steps to
  New Year, then drops hard after the first weekend of January to a ~$240 baseline. Shoulder
  nights sit at the floor with small Fri/Sat bumps, and the Thanksgiving window gets a modest bump.
- Airbnb moved to a single 15.5% host service fee (guest fee removed). A price set under the old
  3% host-fee model now pays out about 13% less: multiply by ~1.15 to hold payout, which pushes
  nights past the old ceiling. Give him both totals (as-is vs offset) before applying anything.
- He asks for a range, not a list of dates — confirm the ends of the range that the screenshot does
  not show and state your default explicitly so he can override it.

## 5. Write, then verify by enumeration

Apply the per-date values, then re-read the calendar for those exact dates and enumerate them
against the intended table. A save toast, a spinner settling, or "looks updated" is not proof.
When the change is done, hand over a per-date table as a file on the Desktop plus the absolute
path, and keep the key dates in the reply body.

## 6. Trip length is a compliance control, not only a booking rule

The city's vacation-rental certificate is triggered by *advertising* a dwelling for periods of 30 days or
less, so the minimum-stay setting decides whether this house is a regulated vacation rental at all (see
`florida-vacation-rental-tax-filing`). Set it deliberately, and set it everywhere:

- **Listing-wide, not per date:** Listings -> the listing -> Edit -> Availability -> Trip length ->
  minimum nights **31** (31, not 30 - "30 days or less" includes 30), maximum nights blank or 90+.
- **The multicalendar bulk editor is not the setting.**
  `airbnb.com/multicalendar/<listing-id>/edit-selected-dates` -> drag a range (a chip shows it, e.g.
  "Nov 20 - Jan 10") -> floating **Custom settings** panel -> Minimum nights -> **Done**. It applies only
  to the selected dates and does nothing until Done is pressed, so every other night of the year keeps the
  listing default and the ad still offers short stays. Use it only to make a window *longer*.
- **Read maximum nights before touching minimum nights.** Hosts commonly set a maximum of 28-30 to dodge
  tenancy rules; with max < min the listing is silently unbookable - no error, no reservations.
- **The monthly discount is the only revenue lever** once stays run 31+ nights (Pricing -> discounts).
  A 31-night stay prices at the nightly rate minus that discount, so cutting 25% to 10% is worth roughly
  $1,000 on a month. Quote the payout effect before changing it.

## Pitfalls

- Do not treat a per-date minimum-nights override as compliance: the licensing tests run on what the ad
  offers on *any* date, so an unedited default elsewhere leaves the trigger live.
- After any trip-length edit, confirm maximum nights >= minimum nights, and re-read the calendar for the
  affected dates. A max below the min kills bookings with no error shown.
- Do not build scraper plumbing for guest-side prices; it does not exist and the host calendar is
  one login away.
- Do not treat the mobile app calendar screenshot as proof of what the host dashboard shows —
  prices there can be Airbnb's suggestions. Confirm on the dashboard before writing.
- Service-fee changes silently rescale payouts on prices set before the change; re-check the fee
  model whenever a payout looks lower than the nightly math implies.
- Copy the browser cookie DB before querying it (the live browser holds a lock), and never kill or
  restart the browser that owns the session.
