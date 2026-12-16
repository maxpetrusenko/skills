# Recruiter-DM Oracle HCM + pay triangulation note

Use when a recruiter/job lead gives only a likely Oracle HCM-backed client, location, and stack keywords rather than a direct career URL.

## Validated pattern

For AMEX Sunrise Java/API outreach, the recruiter omitted client and pay. Public search found a near-exact mirror (`Java/API Engineer III Ex AMEX only - Sunrise, FL`) with a `$60/hr C2C` snippet, but the client remained an inference until confirmed by the recruiter.

When the official AMEX careers page is JS-heavy, use the Oracle HCM host and site number from the page `<base>` tag, then query:

```text
https://egug.fa.us2.oraclecloud.com:443/hcmRestApi/resources/latest/recruitingCEJobRequisitions?onlyData=true&expand=requisitionList.workLocation,requisitionList.otherWorkLocations,requisitionList.secondaryLocations,requisitionList.requisitionFlexFields&finder=findReqs;siteNumber=CX_1,keyword="Java",limit=10,offset=0
```

Then fetch details for candidate ids:

```text
https://egug.fa.us2.oraclecloud.com:443/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?expand=all&onlyData=true&finder=ById;Id="26008913",siteNumber=CX_1
```

## Evidence handling

- Official Oracle HCM API = strongest source for title, location, workplace type, responsibilities, requirements, and campus/address.
- If official API salary fields/flex fields are empty, use Dice/Glassdoor/search mirrors only as pay comparables, not as an official band.
- If a staffing recruiter omits client/pay/employment type, decision should usually be `review`, not immediate scheduling.
- Draft should ask for client/company if releasable, full JD, W2/C2C/direct, duration or contract-to-hire, required hybrid days, and target compensation/rate before a call.

## AMEX comparables from 2026-08-15

- `26008913` — Sr Software Engineer I - Java - Ace Studio Platform, Sunrise FL, `ORA_HYBRID`; Java/Spring Boot-adjacent enterprise platform role.
- `26011903` — Sr Software Engineer I - Enterprise Communications Platform, Sunrise FL; Java/J2EE, Vert.x, Spring Boot, API development, web services.
- Dice mirrors for both AMEX roles showed `USD $123,000.00 - 215,250.00 per year`; a TechFetch mirror for `Java/API Engineer III Ex AMEX only` showed `$60/hr C2C`, which is weak for senior AMEX-caliber work.
