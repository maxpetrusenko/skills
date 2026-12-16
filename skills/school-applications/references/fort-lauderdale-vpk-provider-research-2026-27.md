# Fort Lauderdale VPK provider research pattern — 2026-27

Use when Max asks for cheap/high-quality Pre-K4/VPK options near Fort Lauderdale.

## Core sources

1. Early Learning Coalition of Broward VPK page
   - `https://www.elcbroward.org/vpk`
   - Confirms family flow: get Florida VPK eligibility certificate, then give it to selected VPK provider.

2. ELC Broward VPK provider PDFs
   - By ZIP, 2025-26 example: `https://www.elcbroward.org/sites/default/files/documents/2025-09/2025-26%20VPK%20Providers%20by%20Zip%20Code%209-9-2025.pdf`
   - Alphabetical PDF exists too.
   - These are the fastest authoritative source for "who participates in VPK" by ZIP/city.
   - Extract with `pdftotext -layout`, then grep nearby ZIPs.

3. Florida Early Learning Provider Listing Search
   - UI: `https://coalitionservices.floridaearlylearning.com/CCRR/ProviderListingSearch`
   - Useful JSON endpoint discovered from page JS:
     `https://coalitionservices.floridaearlylearning.com/ProviderListingSearch/GetAllCCRRProviders`
   - Returns statewide JSON as a JSON-encoded string/list with fields such as:
     `DoingBusinessAs`, `AddressLine1`, `City`, `ZipCode`, `CountyName`, `IsVPK`, `IsSR`, `GoldSealProvider`, rates/wrap fields, and program profile metadata.
   - Filter `CountyName == Broward`, `IsVPK == true`, and nearby ZIPs.

4. DCF CARES public child-care search
   - UI: `https://caressearch.myflfamilies.com/PublicSearch/Search`
   - Use to verify licensing, capacity, VPK flag, Gold Seal, public-school status, hours, VPK composite score, and inspection history.
   - The SPA calls `https://caresapi.myflfamilies.com`.
   - Public token flow is visible in the shipped JS and works for public search:
     - POST `/api/user/token`
     - Basic auth value is built from `publicSearch@myflfamilies.com:Cares1234!`
     - JSON body includes `grant_type`, `scope`, `clientId`, and `clientSecret` from the app JS.
   - Then GET `/api/publicSearch/Search?searchText=...&latitude=...&longitude=...` with Bearer token.
   - Do not treat the embedded public credentials as Max secrets; they are public client credentials in the state web app. Do not store new private tokens.

5. BCPS VPK pages
   - Overview/search result source: `https://www.browardschools.com/bcps-departments/early-childhood-education/voluntary-pre-kindergarten-vpk`
   - BCPS says free VPK can be combined with additional Pre-K hours into a full school day; some schools are free full-day, others tuition-supported.
   - Application page: `/vpkapplication` under the same BCPS path.

## Fast extraction commands

```bash
python3 - <<'PY'
import requests, json
url='https://coalitionservices.floridaearlylearning.com/ProviderListingSearch/GetAllCCRRProviders'
obj=requests.get(url,timeout=60).json()
data=json.loads(obj) if isinstance(obj,str) else obj
zips={'33301','33304','33305','33306','33308','33309','33311','33312','33314','33315'}
rows=[]; seen=set()
for r in data:
    z=str(r.get('ZipCode') or '')[:5]
    if r.get('CountyName')=='Broward' and r.get('IsVPK') and z in zips:
        key=(r.get('ProviderID'), r.get('ProviderVPKSISID'), r.get('DoingBusinessAs'), r.get('AddressLine1'))
        if key in seen: continue
        seen.add(key); rows.append(r)
for r in sorted(rows, key=lambda x:(str(x.get('ZipCode')), str(x.get('DoingBusinessAs')).lower())):
    print(r.get('ZipCode'), r.get('DoingBusinessAs'), r.get('AddressLine1'), r.get('City'), 'SR=', r.get('IsSR'))
PY
```

CARES public search skeleton:

```bash
python3 - <<'PY'
import requests, base64, json
api='https://caresapi.myflfamilies.com'
basic=base64.b64encode(b'publicSearch@myflfamilies.com:Cares1234!').decode()
headers={'Content-Type':'application/json','Authorization':'Basic '+basic}
payload={
  'grant_type':'password client_credentials',
  'scope':'openid userprofile caresapi offline_access',
  'clientId':'carespwaclient',
  'clientSecret':'29D28345-C513-47C7-BEA1-EF5125AA03B0'
}
tok=requests.post(api+'/api/user/token',headers=headers,json=payload,timeout=30).json()['access_token']
H={'Content-Type':'application/json','Authorization':'Bearer '+tok}
q='11 SW 11TH ST Fort Lauderdale'
r=requests.get(api+'/api/publicSearch/Search',params={'searchText':q,'latitude':26.111,'longitude':-80.14},headers=H,timeout=60)
for p in r.json()[0]['publicSearches']:
    if p.get('isVPK'):
        print(p['providerName'], p.get('distance'), p.get('fullAddress'), p.get('providerPhone'), p.get('vpkSchoolYearCompositeScore'), p.get('isGoldSeal'))
PY
```

## Quality ranking heuristic

For Max, rank by:
1. Public/BCPS VPK placement if available and logistically sane (cheapest, especially free full-day/Title I). Keep waitlists alive.
2. Private providers accepting VPK certificate with low wraparound cost.
3. Quality signals: Gold Seal, School Readiness participation, VPK composite score, clean recent inspection pattern, hours that cover workday, commute.
4. Montessori preference only after VPK/cost/inspection sanity. A private Montessori that refuses VPK is not a cheap VPK answer.

Treat DCF/CARES inspection summary as triage, not final judgment: if a provider is promising but had violations, read/download the inspection report before recommending strongly.

## May 2026 Fort Lauderdale shortlist from the research pass

Near 33315/central Fort Lauderdale, strongest first-call options:
- Children’s World South — 822 SW 27th St, 954-524-2240; VPK + SR; Gold Seal; score ~6.25; clean recent inspection summary.
- PLG Kids Academy — 1904 SW 4th Ave, 954-523-6480; VPK + SR; score ~5.67; clean recent summary.
- The Little Schoolhouse — 808 NE 3rd Ave, 954-764-3107; VPK + SR; score ~5.72; clean recent summary.
- Middle River Early Learning Center — 1777 N Dixie Hwy, 954-859-6929; VPK + SR; Gold Seal; score ~5.88; clean recent summary.
- Delmar Arts Academy at the YMCA — 1409 NW 6th St, 954-955-5627; VPK + SR; score ~6.22; check violation detail before strong endorsement.
- New Generation Montessori FLL — 450 NW 5th Ct, 954-408-1208; VPK, Montessori-ish; lower score ~5.31; clean recent summary.

Important naming caveat:
- 11 SW 11th St appears as `THE LEARNING SPACE CHRISTIAN ACADEMY` in CARES and as `CHRISTIAN SEED ACADEMY` in the ELC provider list. Verify active license/provider name before relying on it.

## Call script

"Hi, I’m looking for a 2026–27 VPK spot for my son. He will be 4 by Sept 1, 2026. Do you accept the Florida VPK certificate for the school-year VPK program? Do you have availability? What hours are free under VPK, and what is the monthly cost for wraparound/full-day care? Also, can you send tuition/fees and the application link?"

Ask explicitly:
- Is VPK free half-day only, or full-day with paid wraparound?
- Registration/material fees?
- 2026–27 start date and deadline?
- Teacher credentials/curriculum?
- Inspection/licensing concerns if CARES showed recent violations?
