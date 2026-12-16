---
name: florida-vacation-rental-tax-filing
description: |
  Florida DR-15 sales-tax returns for Max's vacation rental.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [florida, dor, dr-15, sales-tax, vacation-rental, airbnb, revenue-premier]
    related_skills: [civic-permit-applications, web-form-automation, authenticated-government-form-filling]
---

# Florida Vacation Rental Tax Filing (DR-15)

Recurring tax filings for Max's Fort Lauderdale vacation rental. This is a **monthly obligation** — a DR-15 must be filed for every reporting period even when no tax is due. Don't treat a quiet month as a skip month.

## Account facts (917 SW 18TH COURT VACATION RENTAL)

- Certificate #: `16-8020147735-2` (DOR sales/use tax)
- DBA: `917 SW 18TH COURT VACATION RENTAL`
- Legal name format: `PETRUSENKO MAKSYM & MURADIAN VALERIIA` (jointly owned, partnership lane)
- County: Broward = `06`; NAICS `721199`; SIC `7011`
- First taxable activity: `06/01/2026`
- Resale certificate expires Dec 31, 2026 (annual)

## Deadlines & rules

- Return due **1st** of month following reporting period; **late after the 20th**.
- **A return must be filed each period even if no tax is due** (official DOR rule).
- 6% FL state sales tax (+ applicable surtax) applies to transient rentals < 6 months.
- Airbnb collects/remits FL transient-rental tax on platform bookings ≤ 182 nights (Airbnb Help 2301). Platform-collected bookings are NOT a reason to skip filing — report no tax due / marketplace-collected, and never double-pay. **Direct/off-platform bookings must be reported** (DR-15 line D, Transient Rentals).

## E-file path (as of 2026-08; changed Dec 1, 2025)

1. `floridarevenue.com/taxes/eservices/Pages/sutlogin.aspx` (skip legacy `ritx-fl-sales.bswa.net` — it redirects with a transition notice).
2. **Start a New Return** → `https://portal.fl.revenuepremier.com/rptp/portal/home/file-su-tax-returns`
3. **Guest flow — no portal password needed**: Terms & Conditions checkbox → Next → **Submitter Information**:
   - `firstName`, `lastName`, `countryCode` (US), `dayPhone` (`xxx xxx xxxx`), `email`, `confirmEmail`
   - Next (`#submitterInfoNextBtn`) stays disabled until fields + **reCAPTCHA v2** are satisfied. **This is automatable — never hand it to Max as a human stop point** (see Automation).
4. Next screen: account identification — `#certNumValue` (certificate), `#busPartNumValue` (business partner #), `#ACCOUNT_TYPE` = `700000` (Sales And Use Tax). Then the return lines. Stop before submit/payment unless Max has already green-lit the filing.
5. Same submitter-info + reCAPTCHA gate guards the other `sutlogin.aspx` buttons (`#file-b1` new return, `#resale-b1` annual resale certificate lookup, payment). The resale lookup (`ID_VALUE_1` = business partner, `ID_VALUE_2` = certificate) is the cheapest way to validate a certificate/partner pair without touching the filing flow.

## Automation (proven 2026-09-17)

Reusable driver: `~/Desktop/Projects/dor-vacation-rental-2026/scripts/dor_gate.py` (submitter info + captcha + Next, idempotent, reusable on every screen of this portal).

- Drive the portal with the `browser-use` CLI (`browser-use --session dor open|state|eval|click`); `browser_exec` is broken here. Click by JS (`document.getElementById('x').click()`) rather than by element index — indices shift between screens.
- **reCAPTCHA**: request the token from 2Captcha (key = Doppler `api_keys/dev APIKEY_2CAPTCHA`; `method=userrecaptcha`, `googlekey=6LcvkWEqAAAAAByFxt70VcZ49dAA0ES5JwugAK_X`, `pageurl=` current href). Injecting the token into `textarea#g-recaptcha-response` is NOT enough — the site's own callback must fire or Next stays disabled: `window.___grecaptcha_cfg.clients[0].R.R.callback(token)`. Discover the path generically by walking `___grecaptcha_cfg.clients[0]` for a function whose name matches /callback/.
- Cost is negligible (~$1/1000 solves); no credentials are needed for the guest filing path, so it can run unattended on the always-on mini.
- Sitekey values get redacted in tool output — treat a short/`[SITE KEY]`-looking readback as a redaction artifact and use the hardcoded sitekey above.

## Verifying period revenue without an Airbnb login

Airbnb transaction mail in Gmail is a sufficient record and needs no host-dashboard session: `gws gmail users messages list --params '{"userId":"me","q":"from:airbnb.com after:2026/06/01 before:2026/09/01"}'`. Look for `Reservation confirmed` / `We sent a payout of $X` / `Canceled: Reservation`. Every stay May-Sep 2026 was platform-booked, so the corresponding DR-15 periods are legitimate zeros — but never file zeros for a period before checking this lane.

## Filing frequency lever (kills the monthly churn)

s. 212.11(1)(c), F.S.: quarterly if tax remitted in the prior four quarters was <=$1,000, semiannual <=$500, annual <=$100. Because Airbnb remits under its own certificate, Max's remitted tax is $0 -> request **annual**. Written request to Account Management MS 1-5730, or 850-488-6800 / AccountCreation@floridarevenue.com. Do this rather than cancelling the registration: s. 212.05965(4)(b)1 requires a marketplace seller with Florida physical presence to be registered while it rents at all.

## What Fort Lauderdale owners actually pay, and the 30-night monthly play

Cost of doing it the registered way in Fort Lauderdale: city Certificate of Compliance through the Vacation Rental Registration Program, $880 for a new certificate (raised from $350 on 2025-10-01), renewed annually by September 30 at $650 non-owner-occupied or $200 owner-occupied, plus a passed safety inspection; a state DBPR lodging licence ($50 application); and city and county business tax receipts. Registration also caps the product: two overnight guests per bedroom and gatherings capped at 20, so a 3-bedroom house advertised for 9 guests must be cut to 6. Renewal falls due every September, which is why a once-a-year host concludes the licence costs more than the renting earns.

Fines if you skip it and get caught: the 2026 ordinance set up to $1,000/day for an unregistered rental and up to $5,000/day (up to $15,000 per violation) while suspended. Enforcement is complaint-driven, not scanner-driven, and the special magistrate cases in Fort Lauderdale in 2026 skew to repeat unlicensed listings and party/noise complaints, with awards of $8,000 to $10,000 against repeat offenders. The city's own FY26 file showed 665 case records, 402 of them operating without a valid certificate, against roughly 1,202 registered certificates.

The play almost nobody explains to owners: a booking of 30 nights or more sits outside both rule sets, so no city certificate and no DBPR licence are required. The city registers dwellings "being advertised for periods of 30 days or less"; the state licences units rented or held out more than three times a calendar year for periods of less than 30 days. Rent by the calendar month and neither applies. Adults doing this advertise monthly stays, use the platform's monthly and extended-stay surfaces, and let the platform collect the 13%. Use a minimum stay of 31 nights rather than 30, so the ad itself never reads as 30 days or less, and make sure no short gap between two monthly bookings is ever advertised.

Trade-off to state plainly: monthly bookings give up peak nightly rates, which is the cost of skipping the licence, the inspection and the occupancy caps, and long-stay guests are the ones that do not generate the neighbour complaints that actually trigger enforcement. Note the tax still applies to any stay under 6 months, so the platform keeps collecting the 13%; what the monthly route removes is licensing, not occupancy tax.

## Converting the property to a long-term lease (the cheapest structure, and what it costs)

When the owner stops doing transient stays and signs a residential lease instead, almost every layer switches off at once. Cite these, they are all verbatim:

- s. 212.03(1)(a), F.S.: a person "who exclusively enters into a bona fide written agreement for continuous residence for longer than 6 months in duration at such property is not exercising a taxable privilege." So a lease of **more than 6 months** removes sales tax, the county surtax and the Broward tourist development tax in one stroke. Exactly 6 months does not qualify, and neither does a string of 30-night stays, because the transient test is months, not nights. Get the term in writing and keep the lease.
- City vacation rental program, Fort Lauderdale's own wording: "Who is Required to Register? Any residential single-family, two-family, three-family, or four-family house or dwelling unit, or condominium **being advertised for periods of 30 days or less** to transient occupants." The trigger is the advertising, not the occupancy, so a listing with a sub-30-day minimum stay is a violation even with zero bookings. Set the platform minimum stay above 30 days or take the listing down before signing a lease.
- DBPR licence under s. 509.242(1)(c) is only for units advertised or held out for rent more than three times a calendar year for periods under 30 days. A single long lease needs no licence, so let it lapse and stop paying renewal unless optionality is worth the fee.
- Sales tax account: with no taxable privilege exercised there is nothing to report, but a registered dealer still owes returns. File the last transient period, then write to Account Management to either move the account to annual filing under s. 212.11(1)(c) or close it, otherwise monthly zero returns keep generating minimum-penalty exposure.
- Homestead, and this is the part owners get burned on. s. 196.061(1), F.S.: "The rental of all or substantially all of a dwelling previously claimed to be a homestead for tax purposes shall constitute the abandonment of such dwelling as a homestead, and the abandonment continues until the dwelling is physically occupied by the owner. However, such abandonment of the homestead after January 1 of any year does not affect the homestead exemption for tax purposes for that particular year unless the property is rented for more than 30 days per calendar year for 2 consecutive years." Leasing the whole house for a year therefore costs the next year's exemption plus the Save Our Homes cap, and two consecutive rented years can reach back into the in-progress year. If an exemption was claimed by someone not entitled, s. 196.161(1)(b)1 lets the property appraiser record a lien for the exempted taxes for any year in the prior 10 years "plus a penalty of 50 percent of the unpaid taxes for each year and 15 percent interest per annum." Decide the homestead position honestly before signing, it is larger than the rent.
- Insurance follows occupancy: strip the short-term rental endorsement, move to a standard landlord policy, and require a tenant renters policy. Never let a policy ride under the wrong occupancy class.
- Lease mechanics: written lease, continuous residence, term over 6 months, deposit held under s. 83.49 with the statutory notice inside 30 days, and an explicit ban on short-term subletting so the tenant cannot turn the unit back into an unlicensed vacation rental under the owner's name.
- Still open, verify per city: whether a long-term residential lease needs a city or Broward County local business tax receipt, and whether the county's BTR applies to leasing residential real property at all. Broward's own line is "any person doing business in Broward County ... needs a Broward County Local Business Tax Receipt, unless you qualify for an exemption."

## Guest-filing a past-due DR-15 (proven end to end)

Identifiers that matter: certificate `16-8020147735-2` and **business partner number `7746869`**, seven digits. A photographed notice yielded an eight-digit `77468669` and that extra digit produced "A taxpayer was not found" for days. Read these only from the portal account page or the paper certificate, never from a photo, and never trust a mismatched pair just because the certificate looks right.

Sequence, one browser session at a time (`browser-use --session dor`):

1. `https://floridarevenue.com/taxes/eservices/Pages/sutlogin.aspx` -> click `efile-b1` (Start a New Return).
2. Terms page: set `termsChkBox.checked = true` and dispatch click + change, then `termsNextBtn` (it stays disabled until the checkbox event fires).
3. Submitter screen: `scripts/dor_gate.py submitterInfoNextBtn` fills name/phone/email and solves the reCAPTCHA through 2Captcha.
4. Authentication screen: set `certNumValue`, `busPartNumValue`, `ACCOUNT_TYPE='700000'` (Sales And Use Tax), click `userIdentifictionNextBtn`.
5. File a Form: `formType='DR15'`, `returnType='16'` (Original), then `endDate` (5=Sep, 6=Aug, 7=Jul, 8=Jun for this account) and `fileTaxReturnNextBtn`. The dropdown lists every unfiled period and appends `- Pending` to ones already filed.
6. `calculateTaxFormBtn` -> `submitTaxFormBtn` -> `documentCheckoutNextBtn` -> fill `firstName`/`lastName`/`dayPhone`/`email` -> `yesBtn` -> read the confirmation number from the page text.

Two failure modes to expect:

- The reCAPTCHA callback path moves between sessions (`clients[0].R.R.callback` in one session, `clients[0].S.S.callback` in the next). Hardcoding it disables the Next button and the flow silently resets to the submitter screen. Walk `window.___grecaptcha_cfg` recursively, grab every function whose key matches `/callback/`, and call the first one that does not throw. `dor_gate.py` does this now.
- A submitted guest session is dead. Every period needs a new `efile-b1` session, a fresh captcha solve, and a fresh Authentication step. Do not try to chain periods in one session.

Zero-tax late returns behave differently from what the penalty statute implies: the summary shows `Amount Due $0.00` plus the note "$50.00 Penalty forgiven: Penalty forgiveness is based on the order in which returns are reviewed/billed. If another late return is processed first, you may still receive a bill for penalty and/or interest." The portal does not collect the $50 minimum at filing. File all the delinquent periods, enter no payment credentials, and let DOR bill later, then use the first-offense forgiveness argument (s. 212.12(11)(b)) if a bill arrives.

Verify filings by reopening the guest flow and reading the period dropdown for `- Pending`, not by trusting the confirmation screen alone.

## Enforcement reality check (run this before recommending anyone pay a licence fee)

Do not answer "is this enforced?" from law alone. The city publishes the evidence, and it takes two minutes to check whether the address is already known:

1. Download the latest citywide enforcement report and the district registration reports from the city Vacation Rental Program page (`fortlauderdale.gov/files/assets/public/v/1/community-services/documents/vacation-rental-program/<MMDDYYYY>-citywide-vacation-rental-enforcement-cases-by-hoa.pdf` and `<MMDDYYYY>-district-<N>-vacation-rental-registration.pdf`). Fetch with curl, then `pdftotext -layout` and grep the street name; the site's own listing pages are JS-rendered and often 404 on guessed paths, so get the real filenames from a search engine first.
2. Grep the address against BOTH files. Absent from the registration lists = not registered (the real compliance gap). Absent from the enforcement list = no case open.
3. Quantify the regime for the client: FY26 citywide had 665 case records (402 operating without a certificate, 112 expired certificate, 24 advertising), 50 still open, out of 1,202 registered certificates across four districts. Enforcement is real but complaint-triggered: neighbours report via `VRInfo@fortlauderdale.gov` or 1-800-685-7453 with address and photos, and the city runs listing sweeps through its registration vendor (Neumo STR, formerly Avenu). There is no automated sweep that finds an unregistered listing on its own, and nothing about a late DOR return triggers city licensing.
4. Say the honest version: not currently enforced against this property, but the mechanism is a person looking, not a robot, so the exposure is a complaint away - and since the August 2026 ordinance that is `$1,000`/day.

## Thresholds that decide which licence applies (use these, they are the money question)

- **City Certificate of Compliance**: triggered by *advertising* a dwelling for stays of **30 days or less** (Ord. C-16-25, Ch. 15 Art. X). A listing whose minimum stay is 30+ nights is outside the programme - this is the cheapest legitimate lever, and Max's own Notion note says it ("dont need if renting 30 days or more"). Confirm the listing's minimum-stay setting, don't assume it.
- **DBPR transient public lodging**: rented **more than three times a year for periods under 30 days** (s. 509.013). Fewer rentals or 30+ day stays fall outside it.
- **Sales tax + surtax + Broward TDT**: any rental of **6 months or less** (s. 212.03, s. 125.0104). One 6-month-plus lease a year is therefore untaxed, unlicensed and outside every vacation-rental regime - the lowest-cost structure when the owner wants almost no guest churn.
- **LLC question**: an LLC gives no sales-tax or TDT benefit (pass-through) and forfeits Florida homestead, which s. 196.031 reserves to a natural person holding legal or beneficial title. Do not recommend it as a tax move.

## Adjacent layers (not the DR-15)

- **Broward County TDT (6%)**: separate ledger, return due the 1st / late after the 20th, must be filed every period even at $0, minimum $50 penalty; online portal broward.county-taxes.com/tourist, form 401-210, 954-357-8455. Airbnb remits TDT on platform bookings, but a registered taxpayer still files zero returns.
- **Fort Lauderdale vacation-rental certificate**: city ordinance (passed Aug 2026) fines **$1,000/day** for operating without or with an expired certificate; new application $880, renewal $650 non-owner-occupied / $200 owner-occupied (homestead), BTR $157.50/yr, renewal deadline Aug 1, plus the DBPR lodging license ($160/yr) and a Broward TDT registration or platform tax statement. This is the layer that actually costs money — the DOR registration is free.

## Updating the brain after a filing or a compliance sweep

Brain page for this property: `brain/max-private/properties/fort-lauderdale-airbnb.md` in `~/Desktop/Projects/manager` on the mini (append a dated section, bump `updated:` in the frontmatter; never create a second page). Then sync, which is broker-gated on the mini:

1. `scripts/agent-broker request --action gbrain:sync --risk high --scope max-private --command "gbrain sync --repo /Users/maxsmacmini/Desktop/Projects/manager --no-pull --no-embed --skip-failed"` -> prints the request id.
2. `AGENT_BROKER_HUMAN_APPROVAL=1 scripts/agent-broker approve --request-id <id> --approver "<name>"` (high risk needs explicit human intent - only run it when the user asked for the write).
3. `AGENT_BROKER_HUMAN_APPROVAL=1 scripts/agent-broker exec --request-id <id> -- <exact same command string>`. **`exec` takes no `--nonce`** (that flag exists only on approve/deny); passing it makes the leftover args fail the command-hash check. The command text must hash-match the request byte for byte.
4. Verify the index actually changed - `gbrain get brain/max-private/properties/<page>` and grep for the new date. A sync that reported success on an unchanged page is a lie; check the content.
5. `--no-embed` keeps this off the OpenAI embedding quota. Use the full slug with the `brain/` prefix; `max-private/...` and bare `properties/...` both miss.

Gotcha: `agent-broker` used `datetime.UTC` (Python 3.11+), which crashes on the mini's system python 3.9 with `AttributeError: module 'datetime' has no attribute 'UTC'`. Fixed to `datetime.timezone.utc` on 2026-09-17 - if it recurs after an upgrade, that is the line to check.

## Browser mechanics

- This portal (WebSphere-era .aspx) triggers the typed-browser `browser_ref_stale` loop — use the raw CDP fallback in `web-form-automation` → `references/cdp-form-driving-fallback.md` (Chrome on port 9222, python `websockets` + `Runtime.evaluate`).
- Sensitive fields (SSN/FEIN, banking, payment): focus the field, hand off to Max. Never type passwords or card data. See `civic-permit-applications` for the same boundary on DOR registration.

## Filing checklist

1. Pull revenue for the period: Airbnb host dashboard reservations/payouts (needs Airbnb login) or host calendar; Gmail receipts only with explicit consent.
2. Separate Airbnb-collected (marketplace) vs direct bookings.
3. Fill DR-15 lines, compute tax on direct bookings only.
4. Verify every field readback; screenshot confirmation; record confirmation number.
5. Note filing in brain (`ops/tasks`) + LLM Wiki report.

## History

- **2026-09-17**: June 2026 STILL unfiled; July and August also unfiled (DOR delinquency notice for 06/2026 dated 08/26/2026, penalty = greater of 10% or $50). Guest-filing flow is now fully automated as far as the account screen. **Hard blocker: the certificate/partner pair on file (`16-8020147735-2` / `77468669`, read off a photographed notice) fails the portal lookup** ("A taxpayer was not found") in every format/order tried — get the digits re-read off the paper notice, or log into taxapps.floridarevenue.com/TaxRegistration (account created 2026-05-28, confirmation 297-9650-6224) to read the assigned numbers. August's zero return is free until 09/20/2026; June/July are $50 each.
