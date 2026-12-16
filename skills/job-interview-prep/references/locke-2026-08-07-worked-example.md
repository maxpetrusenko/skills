# Worked example — Locke (YC S26) 2026-08-07

The full arc from "prep me for my 2:15 interview" to "I don't think I sounded committed" — what worked, what to reuse.

## The ask (14:14, call at 14:15)

"prep me for my 2:15 interview who they are and what to ask"

Time-box was brutal. The winning sequence was exactly TWO parallel tool calls:
1. `terminal date` (confirm how much time is left) + `session_search(query="interview", sort="newest")`
2. From the session hit: the interview was already tracked in this morning's session — Locke, booked 2:15-2:30 ET via cal.com, Google Meet link, interviewer Ainesh Mohan (founding MTS at Locke). Cross-checked JobOps DB row: employer=Locke, title=Founding Member of Technical Staff, applied 2026-08-06.

## Comp discovery — WAS company page (the reusable trick)

`browser_navigate` to `https://www.workatastartup.com/companies/locke`:

- JS-rendered — plain curl returns a 404 HTML shell; `/api/companies/locke` and `/api/jobs?company=locke` also 404.
- The page snapshot (browser accessibility tree) shows everything: tagline ("first AI-native government affairs firm"), batch (S26), team size (2), founder bios (Parth Badhwar — ex-White House, Harris campaign, Deloitte policy), About + Technology paragraphs, and each job card with salary + equity + location + visa policy inline:
  - Founding MTS: `$100K - $200K`, `0.50% - 3.00%`, San Francisco, Full-Time, "US Citizenship/Visa Not Required"
  - Founding Member of Policy Staff: `$72K - $200K`, `0.10% - 2.00%`, SF/DC, "US Citizen/Visa Only"
- No login needed for the company page. No need to click into the job detail for comp.

## Comp anchoring given to Max

- Posted band is not the offer. Senior (7+ yrs, founding slot) → anchor $170-200K, push equity toward 1.5%+.
- Don't trade 2%+ equity for $20K salary — equity is the real upside at a 2-person company.
- Miami vs SF: location is a negotiation lever; remote question was the next clarifying question.
- Rule stated: comp bands are for the negotiation conversation, not the intro call.

## The "why Locke" pitch

Structure that landed: their problem (messy gov data ingestion, LLM triage, agents doing real work, accuracy-is-everything evals) == his shipped stack (CollabBoard AI plan→execute, Shipyard verifier gates, ICANotes triage cut 600-1000/day → 100-200/day, HIPAA EHR trust context). Government/compliance edge (federal background work) is a rare differentiator. Founding MTS at 2 people = maximum ownership = his stated Seed–Series B sweet spot.

## Fit reality-check (the hard lesson)

Post-call: founder wants SF + long hours + total commitment; Max felt he "didn't sound committed" re: family.

Correct judgment: the problem was NOT his phrasing — it was the delivery-model mismatch (SF + long-hours founding grind vs family/Miami/remote + a Bali trip departing ~4 days later). Coaching him to "sound more committed" would have been selling a version of him that doesn't exist, and a 2-person company can't absorb a month-two departure. The honest move: clean warm decline (4 lines, no over-explaining, keep door open) and redirect energy to the in-flight remote roles (OpenRouter FDE, Benchling, Decagon/Kong).

## Reusable one-liners

- "The ingestion pipeline → LLM triage → Slack agents workflow you described is exactly what I've built."
- Fit question to ask yourself: "If I'd sounded more committed, would I have been selling a version of me that doesn't exist?"
