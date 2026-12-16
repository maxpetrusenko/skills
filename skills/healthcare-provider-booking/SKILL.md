---
name: healthcare-provider-booking
description: Find provider for insurance plan; book before deadline.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [healthcare, insurance, appointment, family, dentist, doctor]
    related_skills: [brain-ops, ocr-and-documents, school-applications, dispatching-parallel-agents]
---

# Healthcare Provider Booking (insurance + appointment before a deadline)

## When to Use

Use when Max (or family) needs to see a provider — pediatric dentist, doctor, specialist — under a specific insurance plan, and the appointment must land before a hard date (school starts, trip departure). Classic ask: "find a kids dentist that takes this insurance and book before school Aug 10".

## Workflow

1. **OCR the insurance card first.** Cards come as photos (`~/Downloads/IMG_*.PNG`). Use tesseract:
   ```bash
   cd /tmp && tesseract /Users/maxpetrusenko/Downloads/IMG_7134.PNG out && cat out.txt
   ```
   Extract: carrier + network name, planholder (employer), plan number, subscriber, member ID. Example: Guardian Dental / Boostlingo LLC / G-00039879 / Valeriia Muradian / RAL319271. These exact strings go into the call script and brain page.

2. **Brain-first lookup** (brain-ops protocol): `gbrain search` for family pages, existing provider relationships, school/deadline pages. Check Theo/family pages and the school-registration page for the exact start date. Write the insurance card to a brain page immediately (`gbrain put max-private/family/guardian-dental-insurance` style slug).

3. **Fan out research lanes** (delegate_task). Good split:
   - Lane A: provider shortlist — find offices in-network with the carrier near the family zip, ranked, with phone/address/website + same-week availability evidence.
   - Lane B: benefit structure — what the plan covers (cleanings/exams/x-rays/fluoride) + carrier member-services phone.
   - In delegation context, EXPLICITLY name the search tools (see Pitfall 1). Include the exact carrier/plan/member strings.

4. **Verify in-network via office websites**, not just the carrier's find-a-provider tool (often bot-walled, see Pitfall 2). Visit each office's `new-patients` / `insurance` / `financing` page:
   - Explicit carrier page ("We accept Guardian") = strong signal.
   - "Most PPO plans" or "all dental insurance plans" = medium signal → phone confirm.
   - Office lists other carriers but NOT yours (Delta/Aetna/Cigna/MetLife but no Guardian) = weak match.
   - Note hours: an office open SATURDAYS is a huge advantage for before-school/same-week windows.

5. **Office-level phone verification is the decisive step.** Only the office can confirm (a) your specific plan/network is in-network, (b) new-patient availability in the window. Do NOT book on website signals alone. Build a 30-second call script with exact card strings:
   "Hi, I have [Carrier] plan [plan#], subscriber [name], member [ID]. Is [network] in-network with you? I need a new-patient appointment before [date] — what's the earliest slot?"
   Also give the carrier member-services number (e.g. Guardian 1-888-482-7342) for plan questions.

6. **Write the brain page** for the appointment hunt: verified candidates with phone/address/hours/insurance-signal, what needs phone confirmation, and status "no appointment booked — rule: never book without Max". Link back to the insurance-card page.

7. **When the user later asks "where/when is the appointment?" — verify the CONFIRMED booking, not the candidate.** Phone-made bookings (often by Val or Max, outside Hermes sessions) routinely never reach the brain; the page can sit at "callback pending" while a real appointment exists elsewhere. Before answering with an office's address/phone, run the appointment-details lookup in this order until something confirms the actual booking:
   - Brain page status: `gbrain get max-private/family/<appointment-slug>`.
   - `session_search` for newer sessions mentioning the booking (sort newest).
   - Gmail: `gws gmail users messages list --params '{"userId":"me","q":"dental OR <office> newer_than:7d","maxResults":15}'`.
   - WhatsApp: `wacli messages search "dentist"` / `"dental"` / `"<street>"` (LIKE search, slow — be patient).
   - Web search (Brave API, Pitfall 6) using the user's location hint ("Hollywood Sheridan near Pediatric Associates" → the practice cluster on that block).
   If nothing confirms a booking, SAY SO explicitly and ask — never present the shortlist winner as the appointment. Giving the wrong office's address/phone (because the brain page is stale) is worse than asking one clarifying question. After the user corrects you, update the brain page to the real location/time so the next session doesn't repeat the mistake.

## Pitfalls

1. **Leaf research agents may not have web_search loaded** and will fall back to `search_files` — which searches the LOCAL DISK, returns 0 for web queries, and burns minutes. In every delegation context for web research, explicitly say: "Use `browse.sh search '<query>'` (terminal) or scrapling MCP for web fetches. Do NOT use search_files for web queries — it's a local-disk tool." Also warn them Google search returns a "sorry" bot page; use browse.sh (DuckDuckGo HTML) instead.

2. **Carrier find-a-provider tools are commonly bot-walled**: GuardianAnytime fpapp/search = Imperva/hCaptcha; Zocdoc = DataDome; Google = sorry page; Chamber of Commerce = Cloudflare challenge. Don't sink time reverse-engineering their JS/API. Pivot to browse.sh search + direct office-site verification. Scrapling `stealthy_fetch` CAN load some of these pages' text shells but the actual search is client-rendered — not worth pursuing beyond one probe.

3. **Same-week availability is the real constraint.** When the deadline is days away, rank by hours first (Saturday openings), then in-network signal, then reviews. A 5★ office closed Saturdays can't beat a good office open Saturday for a before-school slot.

4. **Never book without Max.** Provider selection is a user decision; deliver the ranked shortlist + call script + offer to submit the office's online request form. Keep "no appointment booked" state honest in the brain page.

5. **Do not skip phone verification in the brain page.** Mark each candidate with the confirmation status (site signal vs needs-call). Future sessions resume from the call state.

6. **Brave Search API keys rotate via a wrapper, not a static file.** `~/.hermes/scripts/brave-key` is a script, NOT a raw key — reading it with `cat` returns a 9-char stub and curl fails with `SUBSCRIPTION_TOKEN_INVALID`. Use the wrapper: `~/.hermes/scripts/brave-key export` prints `export BRAVE_SEARCH_API_KEY='...'` (parse with sed), or `status` shows rotation state (`next`/`export`/`status`/`reset` subcommands). This applies to any web search on Max's machine, not just provider research.

## Verification Checklist

- [ ] Card OCR'd; carrier/plan/member strings extracted
- [ ] Brain page for insurance card written
- [ ] Research lanes dispatched with explicit web-tool guidance
- [ ] Office sites checked for insurance acceptance signal (explicit > "most PPO" > not listed)
- [ ] Hours checked; Saturday-open prioritized for same-week windows
- [ ] Call script with exact plan/member strings ready
- [ ] Brain appointment page written with candidate list + confirmation status + "not booked"
- [ ] Carrier member-services number provided

## References

- `references/2026-08-04-dentist-hunt.md` — worked example: Guardian Dental card, FLL pediatric candidates, bot-wall routes that worked/didn't.
- `references/2026-08-06-booking-vs-candidate.md` — candidate-vs-confirmed-booking mismatch (Cosmic Smiles vs actual Broward Pediatric Dentists at 4420 Sheridan St Hollywood); lookup order that found the real booking; Sheridan St dental cluster contact details.
