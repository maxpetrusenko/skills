---
name: tte-project
description: Use when Max asks about TTE FileMaker/S3 docs or schema.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [tte, filemaker, s3, supabase, client, real-estate]
    related_skills: [soundvista-project, macos-screenshot-ocr]
---

# TTE — The Terrace Experts (client runbook)

NYC terrace specialists. Website: `tte2.netlify.app`. FileMaker solution
"22_0211" (FM file `vE`, script folder `vE VM ***DO NOT TOUCH***`). FileMaker
Pro 21.0.2 on this Mac; plugins MBS + InspectorPro (the only two ever installed).

## Storage architecture — TWO backends, do not mix

| Content | Backend | Table | Sync |
|---|---|---|---|
| Documents | S3 | Document table (~30 fields) | s3 fields + presigned GET |
| Images/photos | Supabase | Image table (51 fields) | SUPABASE_* fields → website |

### Documents → S3
- Account `649091236416` (us-east-2); bucket `tte-documents-649091236416`
  (BucketOwnerEnforced, no bucket policy).
- Key layout: `tte/documents/<UUID>/<filename>` — filenames URL-encoded IN the key.
- IAM user `tte-filemaker-s3`: `TTEFileMakerDocumentsUploadOnly` (upload) +
  `tte-documents-view` (`s3:GetObject`/`GetObjectVersion`/`ListBucket`, added 2026-08-05).
- Preview = SigV4 presigned GET via custom function `s3PresignedUrl_view` (v2);
  stored Content-Type is `application/octet-stream`, so the presigned URL MUST
  override `response-content-type` + `response-content-disposition=inline` or
  the browser downloads instead of previewing.
- SigV4 gotcha: canonical query params sort by ASCII byte order — `X-Amz-*`
  BEFORE `response-content-*` (X=0x58 < r=0x72), and `response-content-disposition`
  before `response-content-type` (d < t). Reversed order → SignatureDoesNotMatch.
- Reference copy of the working function: `/Users/maxpetrusenko/Desktop/s3presignedurl_view_v2.txt`.
- AWS CLI profiles: `tte` (root of 649091236416; reauth `aws login --profile tte`,
  the `127.0.0.1 refused to connect` page after approving is HARMLESS, CLI still
  completes); `tte-filemaker` (static creds of the IAM user itself — can't read
  its own IAM policies).
- IAM→S3 permission changes take ~15–30s to propagate; AccessDenied right after
  attaching a policy is propagation lag, not a bad policy.

### Images → Supabase
- Image table container fields (`Image`, `ImageThumbnail`), `GetContainerAttribute`
  filesize calcs, `SUPABASE_MODCOUNT` + `SUPABASE_ID_LISTING_IMAGE` sync fields
  feeding the public site.

## Schema map (from Manage Database, 2026-08-05)

**Document table** (~30 fields): docVersion (Number), id_Building, id_Calendar,
id_Envelope, id_Owner, id_Purchaser, id_Unit (Text links), s3FileSize (Number),
s3Key, s3SyncError, s3SyncStatus, s3VersionId, Comment, CreatedBy,
CreationTimestamp, ModificationTimestamp, ModifiedBy.

**Image table** (51 fields): score (Calculation), Project_YN, parent_id,
isArchived, Image_1_ID, Image (Container), ImageThumbnail, id_Unit, id_Project,
id_PreferredImage, id_Owner, id_Listing, id_Company, id_Building, ID_Image
(auto-enter serial, unique), g_ImageID (Global), FoundCount (Unstored,
`ValueCount(List(g_ImageID))`), Description, Artist, SUPABASE_MODCOUNT,
SUPABASE_ID_LISTING_IMAGE.

## Decision framework: "add another bucket" (learned 2026-08-05)

The schema question is "same entity or new entity?", NOT "where does storage live?":

1. **Same kind of documents (same fields, same S3 flow)** → SAME table. Bucket
   name is DATA, not schema. If a second S3 bucket: add `s3Bucket`/`docCategory`
   field and thread it through upload/preview scripts. If just a new category in
   the same bucket: no field needed — the key prefix (`tte/documents/` vs
   `tte/contracts/`) already discriminates.
2. **Different entity with different fields** (contracts w/ parties/amounts,
   video w/ duration/transcode) → NEW table copying the s3 field set
   (s3Key/s3VersionId/s3SyncStatus/s3SyncError/docVersion + audit timestamps).
   Clean second table beats nullable columns on a shared one.
3. **It's actually images** → USE the Image table (already Supabase-wired for
   the website); add an `imageType` discriminator if photo sets must be split.
   Do NOT stuff documents into the 51-field Image table or vice versa.

Always parameterize upload/preview/sync scripts by bucket + prefix (+ table) so
a third bucket is a config edit, not a schema migration.

## Tooling
- `~/Desktop/Projects/filemaker-mcp-server` — MCP bridge to FM Data API
  (`fm_list_scripts`, `fm_execute_script`, `fm_export_ddr`, global search).
- GBrain page `companies/tte` holds the AWS infra detail; the brain is the
  source of truth for infra, this skill is the how-to.

## Screenshots
macOS screenshot filenames contain U+202F before "PM" — copy to a clean path
before OCR (`macos-screenshot-ocr` skill).
