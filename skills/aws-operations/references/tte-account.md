# tte Client Account (AWS 649091236416)

Client "tte" (FileMaker integration). All resources in **us-east-2**.

## Profiles (this Mac, ~/.aws)
| Profile | Identity | Purpose |
|---|---|---|
| `tte` | root of 649091236416 via `aws login` (same-device OAuth, login_session in config) | Admin — IAM changes, bucket inspection |
| `tte-filemaker` | IAM user `tte-filemaker-s3` (static key in ~/.aws/credentials) | Restricted S3 user — upload + view |

## IAM users
- `tte-filemaker-s3` (Arn `arn:aws:iam::649091236416:user/tte-filemaker-s3`)
  - Inline policies: `TTEFileMakerDocumentsUploadOnly` (pre-existing, upload-only), `tte-documents-view` (added 2026-08-05, view).
  - No permissions boundary.

## Bucket
- `tte-documents-649091236416` (us-east-2, BucketOwnerEnforced ownership, no bucket policy, server-side AES256, versioned).
- Object layout: `tte/documents/<UUID>/<file>.pdf` e.g. `tte/documents/89A85BFA-255A-4393-92AA-12447C6D17A6/proposal_temp.pdf`.

## Incident 2026-08-05: AccessDenied on proposal_temp.pdf
User `tte-filemaker-s3` got `s3:GetObject` AccessDenied — it only had the upload-only policy. Fix:

```bash
# 1. Reauth admin (session had expired)
aws login --profile tte        # browser approve; ERR_CONNECTION_REFUSED on callback is HARMLESS
aws sts get-caller-identity --profile tte

# 2. Attach view policy (written to /tmp/tte-documents-view-policy.json first)
aws iam put-user-policy --profile tte \
  --user-name tte-filemaker-s3 \
  --policy-name tte-documents-view \
  --policy-document file:///tmp/tte-documents-view-policy.json

# 3. Wait ~15-30s for IAM -> S3 propagation (first retry right after attach was still 403)

# 4. Verify as the restricted user
aws s3api head-object --bucket tte-documents-649091236416 \
  --key "tte/documents/89A85BFA-255A-4393-92AA-12447C6D17A6/proposal_temp.pdf" \
  --profile tte-filemaker
aws s3 ls s3://tte-documents-649091236416/tte/documents/ --profile tte-filemaker
aws s3 cp s3://tte-documents-649091236416/tte/documents/89A85BFA-255A-4393-92AA-12447C6D17A6/proposal_temp.pdf /tmp/proposal_temp.pdf --profile tte-filemaker
```

Exact policy JSON attached as `tte-documents-view`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:GetObjectVersion"],
      "Resource": "arn:aws:s3:::tte-documents-649091236416/*"
    },
    {
      "Effect": "Allow",
      "Action": ["s3:ListBucket"],
      "Resource": "arn:aws:s3:::tte-documents-649091236416"
    }
  ]
}
```

## Notes
- The login callback URL contains a one-time auth code — never store or echo it.
- Root login cache lives in `~/.aws/login/cache/` (same-device tokens); `aws login` refreshes from there when possible.

## FileMaker solution (client app)
- Script Workspace folder `vE Documents | AWS` holds: `upload all documents | aws`, `upload document | aws`, `preview document | aws`, `get aws secrets`.
- Scripts fetch creds via `get aws secrets` (JSON: AccessKeyId, SecretAccessKey, Region, Bucket) into `$_accessKey`, `$_accessSecret`, `$_region`, `$_bucket`.
- `preview document | aws` builds `$_url_key = "tte/documents/" & GetAsURLEncoded($_id_document) & "/" & GetAsURLEncoded($_filename)` then calls custom function `s3PresignedUrl("GET", bucket, region, url_key, 900, ...)` and `Open URL` (external browser).
- Object keys have URL-encoded filenames baked into the KEY itself (e.g. `CD240208_80%20Clarkson_Amendment%209.pdf`), and stored `Content-Type: application/octet-stream` → plain presigned URLs DOWNLOAD in the browser.
- Preview fix: the `s3PresignedUrl` GET URL must carry `response-content-type=application/pdf&response-content-disposition=inline` (URL-encoded, included in the SigV4 canonical query string). The preview script already computes `$_contentType` from the extension — pass it through if the function accepts a contentType arg.
- Source-level alternative: the upload script computes `$_contentType` but stored objects still land as octet-stream, so the PUT isn't actually sending `Content-Type` (or FileMaker's HTTP PUT drops it). Sending it on upload would make plain presigns preview too.
- Unknown/untested as of 2026-08-05: the `s3PresignedUrl` custom function body (inside the .fmp12 file, not visible from CLI).
