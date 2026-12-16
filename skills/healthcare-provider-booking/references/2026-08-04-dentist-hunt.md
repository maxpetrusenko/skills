# Worked example: Theo's dentist hunt — 2026-08-04

Goal: pediatric dentist taking Guardian Dental, appointment before school (Bayview VPK) starts Mon Aug 10. Card: `~/Downloads/IMG_7134.PNG`.

## What worked

- **Card OCR**: `tesseract IMG_7134.PNG out` → Guardian Dental / Boostlingo LLC / G-00039879 / Valeriia Muradian / RAL319271. Text-only cards OCR cleanly; no vision model needed.
- **Brain-first**: `gbrain search "dental"` / `gbrain query` surfaced Theo's Bayview registration (exact start date), family pages (Nataliia Muradian linked to Valeriia), and FLL location context (33308-area property pages).
- **Search line that worked**: `browse.sh search "<query>"` (DuckDuckGo HTML). Google direct = "sorry" bot page. Zocdoc = DataDome block. Chamber of Commerce = Cloudflare. GuardianAnytime fpapp/search = Imperva/hCaptcha; its JS search was client-rendered (stealthy_fetch got the text shell but no results; API probe returned the shell page).
- **Office-site verification** (the productive path): visit each office's `new-patients`/`insurance`/`financing` page.
  - Cosmic Smiles Pediatric Dentistry (3027 E Commercial Blvd, FLL 33308, 954-246-4777): pediatric specialist Dr. Julian Berlin, open SAT 8am-2pm, "accept most PPO plans", school forms on site → top pick for same-week window.
  - TLC Dental 4 Kids (3001 E Commercial Blvd, 954-414-4633): pediatric, same block.
  - Smiland Dental (2322 E Oakland Park Blvd, 954-589-0292): EXPLICIT Guardian page, 4.8★/309, but closed Sat → only Wed-Fri window.
  - Smile Design Dental: lists Delta/Aetna/Cigna/MetLife but NOT Guardian → weak match.
  - JJ Dental: general/cosmetic, not pediatric → excluded.
- **Brain writes**: `gbrain put max-private/family/guardian-dental-insurance` (card facts) + `max-private/family/theo-dental-appointment-2026-08` (shortlist + call status). Note: `gbrain put` reports `write_through.skipped: no_repo_configured` — that's fine; the page IS stored in the brain DB (verify with `gbrain get`).

## Pitfall confirmed in practice

Delegated lane A (dentist shortlist) had NO web_search loaded and kept calling `search_files` with web queries — local-disk tool, returned 0 every time, burned ~7 minutes against bot walls before the orchestrator's inline browse.sh research outran it. Lesson: delegation context must name the exact working tools (browse.sh search, scrapling fetch/stealthy_fetch) and forbid search_files for web queries.

## Outcome

No booking (correct per rule — never book without Max). Delivered: ranked shortlist, 30-second call script with exact plan/member strings, Guardian member services 1-888-482-7342. Next step for user: call Cosmic Smiles (Sat slot) or TLC, confirm in-network + new-patient availability.
