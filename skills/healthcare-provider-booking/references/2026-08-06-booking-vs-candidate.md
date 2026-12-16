# 2026-08-06 — Confirmed appointment vs candidate mismatch

## What happened

Max asked for Theo's dentist appointment address + phone for today. The brain page
(`max-private/family/theo-dental-appointment-2026-08`) still said Cosmic Smiles was
"SELECTED, callback pending to Val at 216-856-1144" — but the REAL booked appointment
was at a different practice that was never logged anywhere (no brain update, no email,
no WhatsApp, no session). Giving the candidate's details was wrong; Max corrected:
"we had appt hollywood sheridan location near pediatric associates".

## Actual booked practice (durable family fact)

- **Broward Pediatric Dentists — Urrea-Feldsberg, DDS, PA** (Dr. Helena Urrea-Feldsberg)
  - 4420 Sheridan St, Ste E, Hollywood, FL 33021
  - (954) 962-8311
  - info@browardpediatricdentists.com
  - Mon–Fri 8:30am–5:00pm
  - Directly next door to **Pediatric Associates** (4500 Sheridan St, Hollywood FL 33021),
    which is why Max describes it as "the Sheridan location near pediatric associates".

Other pediatric dentists on the same Sheridan St block (for future reference):
- Baitner Pediatric Dentistry — 4480 Sheridan St, (754) 263-2433
- AC Pediatric Dentistry & Orthodontics — 4919 Sheridan St, Units 50-51
- TLC Dental — Hollywood location, tlcdental.com

## Root cause

Phone-made bookings by Val/Max happen outside Hermes sessions and never reach the
brain. "Candidate selected, callback pending" is NOT a booking. When asked for
appointment details, the answer must come from a confirmed source, not the
shortlist winner.

## Lookup order that worked

1. `gbrain get max-private/family/theo-dental-appointment-2026-08` — stale candidate only
2. `session_search` (dentist/dental/theo queries, newest) — only the Aug 4/5 sessions
3. Gmail search via gws for "dental OR cosmetic newer_than:7d" — only job-spam hits
4. `wacli messages search "dentist|dental|sheridan"` — nothing recent
5. Brave search "pediatric dentist Sheridan Street Hollywood FL" — found the cluster;
   "Pediatric Associates Hollywood Sheridan" confirmed 4500 Sheridan St → 4420 is the
   adjacent pediatric dental practice.

Lesson: when the user gives a location hint ("near Pediatric Associates"), web-search
THAT hint rather than trusting the brain's last-known candidate.
