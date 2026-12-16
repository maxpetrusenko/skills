---
name: aws-operations
description: "Use for AWS IAM/S3 AccessDenied fixes and S3 view perms."
---

# AWS Operations (CLI, IAM, S3)

Class-level guide for AWS work from Max's Mac. Covers diagnosing `AccessDenied` errors, granting S3 permissions to IAM users, refreshing the `aws login` admin session, and verifying access with real calls.

## When to use
- "add view perms" / "grant access" / "AccessDenied" for an AWS IAM user or S3 bucket
- `aws` commands fail with expired session / missing credentials
- Any S3 permission question on the tte client account (see `references/tte-account.md`)

## Machine setup (profiles)
Profiles live in `~/.aws/config` and `~/.aws/credentials` (credentials file holds the static-key profiles). Env vars normally unset — always pass `--profile`.

- `tte` — admin/root of account 649091236416 (`login_session` via `aws login` same-device OAuth). This is the profile you use to change IAM.
- `tte-filemaker` — static-key profile for IAM user `tte-filemaker-s3` (the restricted S3 user). If a task involves that user being denied, THIS is the identity to test with.

## Re-authenticating the admin session
When the admin profile errors `Your session has expired. Please reauthenticate using 'aws login'`:

1. Run in a PTY/background: `aws login --profile tte` (opens default browser, prints an authorize URL).
2. Max approves in the browser.
3. **Pitfall — harmless callback failure:** the browser often shows `127.0.0.1 refused to connect` / `ERR_CONNECTION_REFUSED` on the oauth callback. The login STILL succeeds. Do not re-run; check the process output for `Updated profile <name> to use ... credentials` and exit code 0, then confirm with `aws sts get-caller-identity --profile tte`.
4. The `aws login` flow is interactive (needs a TTY) — run it in background with pty, not as a plain foreground call.

## Diagnosing S3 AccessDenied
- Read the error's denial reason: `no identity-based policy allows the s3:GetObject action` = user has no allow (IAM identity policy); `because a bucket policy ...` = bucket-level deny.
- Check which identity a profile really is: `aws sts get-caller-identity --profile <name>`. A profile may BE the denied user (e.g. `tte-filemaker` = `tte-filemaker-s3`), so it cannot fix its own IAM — you need the admin profile.
- Bare users often can't even self-inspect (`iam:GetUser`, `s3:ListBucket`, `s3:GetBucketPolicy` all denied). Don't waste time probing with the restricted profile; switch to admin.

## Adding S3 view permissions (identity-based)
Attach an inline policy to the user with the admin profile:

```
aws iam put-user-policy --profile tte \
  --user-name tte-filemaker-s3 \
  --policy-name tte-documents-view \
  --policy-document file:///tmp/tte-documents-view-policy.json
```

Canonical view-only policy (GetObject + GetObjectVersion on objects, ListBucket on bucket):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": ["s3:GetObject", "s3:GetObjectVersion"], "Resource": "arn:aws:s3:::BUCKET/*" },
    { "Effect": "Allow", "Action": ["s3:ListBucket"], "Resource": "arn:aws:s3:::BUCKET" }
  ]
}
```

Verify the policy landed: `aws iam list-user-policies` / `aws iam get-user-policy` (also check `get-user` for a PermissionsBoundary — a boundary can silently nullify the allow).

## PITFALL: IAM → S3 propagation lag
Immediately after `put-user-policy`, S3 can STILL return `not authorized ... no identity-based policy allows` for ~15-30 seconds even though the policy is correctly attached. This is propagation, not a bucket-policy problem. Wait ~15-30s, then retry — do not go chase bucket policies or re-attach. (In this session, a head-object right after attach was 403; 15s later the same call was 200.)

## Verifying access (always do this, as the restricted profile)
- `aws s3api head-object --bucket BUCKET --key <exact failing key> --profile <restricted>` — must return 200 with ContentLength/ETag.
- `aws s3 ls s3://BUCKET/prefix/ --profile <restricted>` — proves ListBucket works.
- Real end-to-end proof: `aws s3 cp s3://BUCKET/<key> /tmp/test.out --profile <restricted>` then `rm`.
- As admin, rule out bucket-level blocks: `get-bucket-policy` (NoSuchBucketPolicy = none), `get-bucket-location`, `get-bucket-ownership-controls` (BucketOwnerEnforced is normal).

## S3 "preview" vs "download" (presigned URL response overrides)
A browser renders a PDF inline only when the response is `Content-Type: application/pdf` (and not `Content-Disposition: attachment`). Objects uploaded with wrong/absent content type are stored as `application/octet-stream` → every valid GET forces a DOWNLOAD, even after GetObject is granted. This is a metadata problem, not a permissions problem.

- Fix without rewriting objects: presigned GET URL with `response-content-type=application/pdf` + `response-content-disposition=inline` (URL-encoded). Verified on real object: plain presign → 200 `application/octet-stream` (download); override presign → 200 `application/pdf` + `inline` (browser previews).
- boto3 one-liner:
  `s3.generate_presigned_url('get_object', Params={'Bucket': B, 'Key': K, 'ResponseContentType': 'application/pdf', 'ResponseContentDisposition': 'inline'}, ExpiresIn=900)`
- **SigV4 gotcha:** the `response-content-*` overrides are ordinary query params — they MUST be in the canonical query string when computing the signature. boto3 handles this; hand-rolled SigV4 (e.g. a FileMaker custom function) that appends them after signing gets 403s.
- Alternative at source: set `Content-Type` correctly at upload (PUT with the header); then plain presigns preview too. Existing objects need a metadata rewrite (copy-object) to benefit.
- **PITFALL — never capture a presigned URL from terminal output:** the tool sandbox masks `AKIA...` credentials in output, so a URL captured into a shell variable is redacted and curl fails 403. Generate AND fetch in the same process (Python/boto3 + requests). See `scripts/presign-preview.py`.

## Output style
- Report Problem → what was attached → verification proof (real tool output), then the gotchas. Plain text, no fluff.

## Support files
- `references/tte-account.md` — tte account specifics: account ID, profiles, users, bucket, exact policy + commands used.
- `scripts/presign-preview.py` — generate a presigned GET URL (plain or with pdf/inline overrides) and probe the response headers in-process, avoiding the output-redaction pitfall.
