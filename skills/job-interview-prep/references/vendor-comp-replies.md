# Comp replies when a staffing vendor or hiring-platform recruiter asks for your number

Depth for the comp side of SKILL.md. Applies when the req comes from an agency, a staffing chain
(Clifyx/Cynet/TCS/HCL-style), or a hiring platform that places engineers with clients, rather than from the
employer's own recruiter.

## 1. Recognize the model before pricing it

| signal in the mail | what it actually means | consequence |
| --- | --- | --- |
| "Legal Business Name (if applicable)", a monthly rate, an exclusivity request | contract placement through a vendor | price as a contractor, and ask who carries the margin |
| "Position: Full-Time" from a vendor domain, several metros listed | client FTE seat sourced by a vendor | the client's band applies and the vendor submits at the bottom of it |
| the platform publishes market medians by country on its own site | platform bench economics | his rate gets compared to their nearshore bench, not to the client's US band |
| the JD names an industry organ ("our bank-wide AI department", "our clinical teams") | the end client is that industry | price to that industry's band, never to the bare title |

A monthly number inside a vendor thread is a deployment rate, not a salary. Ask whether it is what he grosses
or the client-side figure with a margin deducted, plus the payer entity and the currency. A role re-blasted
weeks after the first posting is either still open or the vendor is stacking resumes; neither justifies
softening his number.

## 2. Source hierarchy for the number (strongest anchor first)

1. his own confirmed rate for the same metro and stack, recovered from his mail with an `in:sent` query — this
   is the number a vendor will hold him to, so know it before someone else quotes it back at him
2. the same vendor's earlier quote for a comparable req (their own published band, which is the closest thing
   to the client's ceiling they will admit)
3. H-1B/LCA disclosure data by metro and level (`h1binfo.org` and similar DOL-derived sites) — the closest
   public proxy for what vendors actually put on paper, and it is per-city
4. base-salary guides and Glassdoor's BASE range for the band a salaried seat will land in
5. levels.fyi or Glassdoor total-pay only for big-tech architecture tracks; total pay is inflated by equity
   and bonus and must never be restated as base
6. the JD's own metro list, for a cost-of-market adjustment when the band came from a different city

## 3. Conversion, so both frames are on the table

- monthly to annual: x12. hourly about annual/2080, before unpaid holidays and PTO.
- W2 to 1099/C2C: add 25-30% for self-employment tax, insurance and time off, or the equivalent number is a
  pay cut dressed as parity.
- Put the FTE number and the contract number in the SAME reply, so the vendor cannot quietly choose the
  cheaper frame on his behalf.

## 4. The reply

1. Resolve who he means first (see the name-collision pitfall in SKILL.md), then confirm the metro he wants
   and say plainly why that metro suits him.
2. Name ONE target plus a stated floor. A range whose bottom sits below his floor becomes the offer, because
   the vendor submits at the bottom.
3. Never volunteer an old low confirmation (an hourly all-inclusive rate he accepted months ago). If pushed
   on current rate, state the contract rate he is working from and let them react.
4. Ask in the same mail: end client, client payroll vs W2 through the vendor vs 1099, hybrid cadence and which
   site, bonus and benefits, interview steps and timeline. One submission-ready mail, not a thread of Q&A.
5. Attach the resume from disk and give the LinkedIn/GitHub/site links when they ask; keep the links in the
   resume's own set so the profile they open matches the resume they read.
6. Check dual submission before he is submitted: if another vendor already represented him to the same end
   client in the same metro, say so out loud — duplicate submissions can sink both.
7. Never grant exclusivity in writing because a vendor asks for it. Staying non-exclusive costs him nothing.
8. Verify the send by reading each id back (To/Subject/In-Reply-To) rather than trusting the API's success.

## 5. Numbers already confirmed

Once he has confirmed a number in writing, do not re-open it unprompted. Carry structure instead: "W2 with
benefits, that number stands; 1099/C2C, it needs the uplift." That is a condition, not a renegotiation. Fix a
stale detail from the offer-prep block (a wrong start year, an expired availability line) in one line in the
next message, with no apology paragraph.
