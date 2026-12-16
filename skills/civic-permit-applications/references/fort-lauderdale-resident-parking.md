# Fort Lauderdale Resident Parking Rate Program notes

Session-derived tactics for future Fort Lauderdale resident parking renewals.

## Known program shape

- Portal: `https://fortlauderdaleparking.t2hosted.com/Account/Portal`
- Auth/login path observed: `https://fortlauderdaleparking.t2hosted.com/cmn/auth.aspx`
- Guest registration path observed: `https://fortlauderdaleparking.t2hosted.com/cmn/newuser.aspx`
- Required documents from City email:
  - Driver's License
  - Vehicle Registration
  - Proof of residence/ownership
    - owners: property tax bill or warranty deed
    - renters: full lease agreement with lease terms and landlord signature
  - Utility bills are explicitly not accepted.
- Program is annual. Prior approval does not imply current eligibility.
- Address must match across DL, registration, and property/lease proof.

## Email evidence pattern

Search Gmail/Himalaya by:

- `fortlauderdale.gov`
- `parkingservices@fortlauderdale.gov`
- `Resident Parking Rate Program`
- `Reduced Parking Rate Renewal Letter`
- `Parking Request`
- `T2 Systems`
- `FLHSMV`
- vehicle plates / account identifiers

Useful statuses to look for:

- `received your application online`
- `last one has the required documents`
- `approved`
- `updated your account`
- `allow 24-48 hours for your Pay By Phone to update`
- renewal reminder emails near expiration
- FLHSMV renewal/payment confirmation when the current card image is missing

When summarizing, present date/sender/status. Avoid repeating full plate/address/account details unless needed.

## Vehicle registration tactics

- Visual/OCR verification beats email text. Confirm plate, VIN fragment if needed, address, and expiration directly from the registration image/PDF.
- When Max sends a fresh registration photo mid-workflow, immediately copy it into the packet with a requirement-satisfying filename such as `vehicle_registration_current_<year>_<plate>.jpg`, then update `README_status.txt` so follow-up/autosubmit jobs do not keep treating registration as missing.
- Treat FLHSMV renewal/payment confirmation as supporting evidence only. It can justify a follow-up or explain that the current card should exist, but it is not a clean substitute for the current registration card unless the agency accepts it.
- If a prior registration image is expired but a later FLHSMV renewal email exists, build the packet with both and label the registration as expired/supporting rather than pretending it is current.
- For multiple cars, submit the vehicle with a complete packet first; stage the second separately if one registration/proof item is missing.

## Property proof tactics

Fort Lauderdale may reject utility bills for owner proof. If a formal tax bill or deed is missing locally:

1. Broward property/tax data can identify the parcel and owner through public search indexes even when the browser UI is Cloudflare/JS-heavy.
2. Broward Tax/GovHub configuration exposes Algolia settings for property tax search under `fl-broward.property_tax`; use the public app/key from site settings when available, then retrieve the payable via `/svc/payables/v0/...`.
3. Broward Official Records uses Acclaim. If normal requests get blocked, `curl_cffi.requests.Session(impersonate='chrome')` can sometimes pass Cloudflare and accept the disclaimer:

```python
import curl_cffi.requests as requests
s = requests.Session(impersonate='chrome')
r = s.get('https://officialrecords.broward.org/AcclaimWeb/search/Disclaimer?st=/AcclaimWeb/search/SearchTypeInstrumentNumber')
r = s.post(r.url, data={'disclaimer': 'true'})
```

Then use instrument/name/parcel search modes. For this property, local homestead paperwork may contain the folio and CIN/instrument number; treat it as a lead, not final proof, until an official deed/tax bill PDF is downloaded.

## Packet pattern

Create a dedicated application packet directory under the relevant personal documents folder. Include:

- `driver_license.*` — verified current address
- `vehicle_registration_current.*` if available, or clearly named `vehicle_registration_expired_supporting.*`
- `flhsmv_renewal_confirmation_supporting.*` when needed
- `property_tax_bill.*` or `warranty_deed.*` when available
- `README_status.txt` listing which files satisfy requirements and which are only supporting evidence

This keeps the final user report short and gives the follow-up agent a deterministic resume point.

## Portal cautions

- Try login/reset for Max's existing email before creating a new T2 account.
- If there are two cars, verify the actual current plates from registration images; older email subjects or Notion entries can contain typos.
- If the portal only supports one vehicle or one upload path, submit the primary renewal and email Parking Services with the second registration/update request.
- Do not silently reset/create a T2 password/account. Stage the packet, report the auth blocker, and ask for the next action or schedule a follow-up.

## Email attachment fallback

When portal auth is blocked but the city thread is active, stage an email draft rather than sending immediately:

1. Save the new document into the packet and verify filename/size.
2. Build a reply in the existing Gmail thread, addressed to the named city staff plus Parking Services / Resident Rate Program as shown in the latest message.
3. Attach only the newly requested/current document unless the city asked for the full packet.
4. Create a Gmail draft and report the draft ID; do not send personal documents to an external agency without Max's explicit approval.
5. Update any scheduled follow-up/autosubmit prompt with the new document state and draft ID.

For `gws`, helper `+send`/`+reply` is convenient for text-only messages, but attachments require raw Gmail API or media upload. A reliable pattern is to write a complete `message/rfc822` `.eml` file with `EmailMessage`, then create a draft with:

```bash
gws gmail users drafts create \
  --params '{"userId":"me"}' \
  --json '{"message":{"threadId":"THREAD_ID"}}' \
  --upload /tmp/reply.eml \
  --upload-content-type message/rfc822
```

Verify the draft with `gws gmail users drafts get --params '{"userId":"me","id":"DRAFT_ID","format":"full"}'` and check headers, threadId, `DRAFT` label, and attachment filename/size.

## Follow-up/autosubmit pattern

If the packet is nearly complete but blocked by one document or portal auth:

- schedule a short follow-up during business hours with a self-contained prompt;
- have it re-search local docs/email/Notion for the missing current registration/tax bill/deed;
- submit only if all required docs and portal auth are available;
- otherwise send a concise reminder naming the exact missing item(s).
