# Fort Lauderdale vacation rental / B&B licensing notes

Use for Fort Lauderdale/Broward/Florida short-term rental or “B&B” licensing packets.

## Classification

For a normal Airbnb / whole-home short-term rental at a single-family home, use **Vacation Rental – Dwelling**, not “bed and breakfast,” unless the operator will actually provide breakfast/food service. Calling it a B&B can push the task into food-service/lodging requirements that are not needed for a standard vacation rental.

Room-only in an owner-occupied homestead is a different lane: Fort Lauderdale says the DBPR lodging license may be exempt if the owner is homesteaded/owner-occupied and rents only a room; the city wants a notarized letter or owner-occupied homestead statement for that exemption.

## Fort Lauderdale order of operations

Fort Lauderdale requires state and county items **before** the city Vacation Rental Registration:

1. **Florida DBPR Hotels & Restaurants**
   - License: Vacation Rental – Dwelling for single-family / townhouse / duplex/triplex/quad dwelling units.
   - Online guide: `https://www2.myfloridalicense.com/hotels-restaurants/licensing/vrtsp-guide/`
   - Apply online dwelling: `https://www.myfloridalicense.com/intentions2.asp?chBoard=true&SID=&boardid=200&professionid=2007`
   - DBPR account: `https://www.myfloridalicense.com/datamart/mainMenuFLDBPR.do`
   - Broward is District 2 / Ft. Lauderdale; renewal date Dec 1; half-year fee begins Jun 1.

2. **Florida Department of Revenue sales tax**
   - Portal: `https://floridarevenue.com/taxes/eservices/Pages/filepay.aspx`
   - If Airbnb/hosting platform collects/remits Florida sales tax, Fort Lauderdale accepts the city tax statement or notarized letter naming the platform and specifying State of Florida Sales Tax.
   - If direct/off-platform bookings are planned, register and remit directly.

3. **Broward County Business Tax Receipt (BTR)**
   - Official page: `https://browardtax.org/business-tax-receipt/`
   - Apply: `https://county-taxes.net/broward/btexpress/apply`
   - Required for businesses operating in Broward County, including home-based/sole-proprietor businesses.

4. **Broward County Tourist Development Tax (TDT)**
   - Official page: `https://www.broward.org/RecordsTaxesTreasury/TaxesFees/Pages/TouristDevelopmentTaxes.aspx`
   - Rate: 6% for rentals/leases of living quarters for 6 months or less.
   - Registration form: `https://www.broward.org/RecordsTaxesTreasury/TaxesFees/Documents/TDT-Form_401-210_Registration.pdf`
   - If Airbnb/hosting platform collects/remits Broward TDT, Fort Lauderdale accepts the city tax statement or notarized letter naming the platform and specifying Broward County Tourist Tax.
   - If direct/off-platform bookings are planned, register and remit directly.

5. **City of Fort Lauderdale Vacation Rental Registration**
   - Requirements page: `https://www.fortlauderdale.gov/government/departments-a-h/community-services/community-enhancement-and-compliance/administrative-services/vacation-rental-program/property-registration`
   - Portal: `https://aca3.accela.com/FTL`
   - Contact: `VacationRental@fortlauderdale.gov`
   - Fee observed on official page: $880 per folio, includes first inspection; $100 reinspection/no-show/safety inspection; transfer rental agent $50.
   - City Business Tax account is generated and invoiced after Vacation Rental application approval.

## City-required packet items

Typical packet checklist:

- DBPR Vacation Rental Dwelling license/certificate, unless room-only homestead exemption applies.
- Florida DOR sales-tax certificate **or** notarized platform-tax statement for Florida sales tax.
- Broward County BTR account/receipt.
- Broward TDT account/certificate **or** notarized platform-tax statement for Broward Tourist Tax.
- BCPA property ownership proof.
- Sunbiz ownership proof only if property/applicant is a business entity.
- Letter of authorization only if applicant is not the owner / applying under a manager/entity.
- Blank/sample guest lease agreement including property information and city-required terms.
- Sketch or photo of off-street parking spaces with exact statement: **“No on-street parking permitted.”**
- 24/7 responsible/local designated representative contact.
- Noise-level detection device confirmation/details for inspection readiness.

## Reliable data sources / tactics

- Verify folios on BCPA and property tax sources before filling forms; do not rely on old scratch notes. For 917 SW 18 Court, the verified folio in this session was `504216120800` and BCPA reported 3 beds / 2 baths / 1 unit.
- BCPA PDFs/building cards are useful for bedrooms, baths, units, building type, and ownership.
- Search Gmail before starting new portal work: DBPR application receipts may reveal an old `Application #` / `File #` even when no active license exists. Treat old incomplete applications as evidence/history, not approval.
- Cross-check DBPR public license search for an active Hotels & Restaurants/Vacation Rental license before assuming a prior application completed.
- Use staged packet directories with subfolders like `property-docs/`, `official-requirements/`, `city-templates/`, `drafts/`, `parking/`, and `email-evidence/`.
- For Fort Lauderdale parking proof, Google Maps/Street View screenshots can be enough to stage an initial parking sketch when they clearly show off-street driveway spaces; label the image with the required city language **“No on-street parking permitted.”**
- Fort Lauderdale individual PDF downloads may block scripted `requests` with Akamai even when the HTML page is accessible. Do not treat that as a dead end: use the headed/gstack browser for downloads, or draft notarized letters where the official page explicitly allows notarized-letter substitutes.
- For Broward TDT PDFs, inspect AcroForm fields with `pypdf` to build a missing-fields checklist before filling.

## Missing fields to surface early

Ask/verify these before submission/payment:

- Rental start date.
- Applicant structure: personal names / sole proprietor vs LLC/DBA.
- Airbnb/platform-only vs direct/off-platform bookings.
- 24/7 responsible party contact.
- Payment method.
- EIN/SSN/tax ID choice; never guess.
- Whether the user wants owner-occupied room-only exemption or whole-home vacation rental.

## Portal prefill checkpoints

- Use a headed/gstack browser for DBPR/LauderBuild when Max wants visibility or review before payment.
- If DBPR login lands on password reset or a secret-question page, stop and ask for the current password or exact security answer; do not attempt to guess personal answers.
- If LauderBuild/Accela reset says no account for expected emails, record that in the packet blockers and avoid creating a duplicate account until Max confirms the intended email/username.
- For each portal, aim for the review/checkout page, then pause before payment/card entry or final submission.
- Maintain a `portal_prefill_blockers_YYYY-MM-DD.md` file in the packet when credentials, SSN/EIN choice, responsible-party details, or portal account state block completion.

## Final response shape

For Max, keep the closeout short: packet path, key correction(s), what is staged, exact blockers, and next concrete action. Avoid dumping full application narratives in chat; put detail in the packet README/reference files.
