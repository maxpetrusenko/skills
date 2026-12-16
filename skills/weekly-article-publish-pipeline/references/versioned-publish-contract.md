# Versioned Publish Contract

## Shape

The controller emits a single wire payload with a `contractVersion` field (integer), an `article` (Markdown), `articleSha256` (exact hash of the article body), and a serialized review. A receiver must accept the FULL range of versions the live controller can emit — generally v1/v2 (legacy) plus v3/v4 (current evidence-gated).

Branches on version:
- v1/v2 (legacy): YAML-style review, word-count and source-count checks, image URL present. Backward-compatible path.
- v3 (current, partial evidence): `publicationDate` required.
- v4 (current, full evidence): the review is canonical JSON bound to the article hash, plus explicit evidence objects.

## v4 exact-hash binding

Parsed review must contain `article_sha256` equal to the submitted `articleSha256`. If a receiver hard-codes `contractVersion !== 2` and throws, a live controller sending v4 gets every payload silently dropped. Never hard-reject newer versions; validate per-version and carry the legacy path forward.

## v4 evidence gates

Each gate is a separate object on the payload; validate each independently and reject with the specific message on failure:
- `framework`: `id` + `version` + `sha256 === CANONICAL_FRAMEWORK_SHA256`. The canonical sha is a repo constant shared across the controller and all receivers — a mismatch means the receiver is validating against a stale framework, not that the article is wrong.
- `readiness`: `status === 'pass'` with individual factual/editorial/semantic/format sub-gates. A non-pass status must fail.
- `researchEvidence`: producer, status, manifest + `manifestSha256` bound to the manifest JSON.
- `image`: provider (e.g. `wikimedia_commons`), `imageUrl` must be on the allowed provider host (e.g. `upload.wikimedia.org`), plus sourceUrl/alt/author/license.

## v4 inspected-source capture proof

Each `researchEvidence.manifest.inspected_sources[i]` must carry a capture proof: `source.inspected === true`, a `source.locator`, an `inspection_proof` (or `capture_receipt`) whose `url` matches `source.url`, a `tool` in the allowed inspection set, a `status` in `captured|extracted|verified`, a valid `content_sha256`, and a locator.

The locator field name is the trap: the controller emits it as `inspection_proof.content_locator` (and mirrors it at `source.locator`), NOT `inspection_proof.locator`. A receiver checking `!proof.locator` rejects every valid v4 payload with `Version 4 inspected source N lacks capture proof`. Accept `proof.locator || proof.content_locator || source.locator`. Any receiver covering a target's own-domain host (a Netlify function, a Coolify app, or a Cloudflare Worker at `manager/workers/weekly-blog-publisher/`) is a separate deployment that needs the same change; a fix deployed to one does not cover the others.

## Rendering anti-bypass checks

Regex on Markdown is not enough. Two concrete bypasses to close:
1. An image written as inline code (`` `![alt](url)` ``) can satisfy a naive `!\[.*\]\(url\)` regex. Require the URL to be a real `img` node in the SANITIZED rendered output (or parse the Markdown token), so inline-code and fenced-code substitutes fail.
2. Prose written inside a code fence must not be counted as article content. Strip fenced code blocks before word-count / content presence checks, or the body can "pass" on content that never renders.

## Guard rails

- Validate the whole payload once, synchronously, before any write; return the first failing gate's specific message (fail-fast), not a generic "invalid".
- A duplicate run with the same runId/pub hash is idempotent (no double insert). A changed article hash on an existing published record must be a distinct error (409-style), not a silent overwrite.
- Keep `validatePublishPayload` synchronous when the endpoint calls it synchronously; do not introduce async validation unless every caller awaits it.
- Preserve an existing Markdown renderer that already handles adjacent fences and inline code; do not "fix" a renderer that already works.

## Test vectors

Build a helper that produces a valid v4 payload, then override harness fields to target a single gate. A top-level `articleSha256` override that doesn't match the article body fires the wrong gate (the article-sha check) — to test the REVIEW hash binding, override the parsed review's `article_sha256` while keeping the top-level consistent. Read which gate actually threw before assuming a code bug.
