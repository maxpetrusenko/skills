# Oracle HCM career-page job details API

## Use case

When a recruiter DM or job lead points at a company career page backed by Oracle HCM / Oracle Recruiting Cloud, the visible page can be JS-heavy and generic extractors may return an empty body. The official details are often still available from Oracle's REST API and are stronger evidence than recruiter copy or search snippets.

## Pattern validated on AMEX, 2026-08-15

Public AMEX role page:

```text
https://careers.americanexpress.com/en/sites/CX_1/job/26008840/
```

The HTML `<base>` tag exposed:

- `data-apibaseurl="https://egug.fa.us2.oraclecloud.com:443"`
- `data-sitenumber="CX_1"`
- numeric job id in the URL: `26008840`

The working details endpoint was:

```text
https://egug.fa.us2.oraclecloud.com/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?expand=all&onlyData=true&finder=ById;Id="26008840",siteNumber=CX_1
```

Important: the shorter `hcmRestApi/CandidateExperience/recruitingCEJobRequisitionDetails` path returned a 200 with an empty body in this case; the reliable path included `/hcmRestApi/resources/latest/`.

## Fields worth extracting

- `Title`
- `Category`
- `RequisitionType`
- `PrimaryLocation`
- `WorkplaceType` / `WorkplaceTypeCode`
- `ExternalResponsibilitiesStr`
- `ExternalQualificationsStr`
- `workLocation` for exact campus/address
- `requisitionFlexFields`, especially `Prompt: Salary Range`

In the AMEX case, `requisitionFlexFields` carried the official compensation: `$123000 - $215250 annually + bonus + benefits`.

## Minimal Python probe

```python
import json, urllib.parse, urllib.request

host = "https://egug.fa.us2.oraclecloud.com"
site = "CX_1"
job_id = "26008840"
url = host + "/hcmRestApi/resources/latest/recruitingCEJobRequisitionDetails?" + urllib.parse.urlencode({
    "expand": "all",
    "onlyData": "true",
    "finder": f'ById;Id="{job_id}",siteNumber={site}',
}, safe=';=",')
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
item = data["items"][0]
print(item["Title"], item["PrimaryLocation"], item.get("WorkplaceType"))
print(item.get("requisitionFlexFields", []))
```

## Recruiter-triage note

For staffing/recruiter threads, use this API to ground role title, location/hybrid status, requirements, responsibilities, and official salary band. Availability can still be stale: if the recruiter says the role is filled, treat the API/posting as public context, not proof that it is still open.
