# Revision preflight: package and proof contract

Use this checklist before a revision leaves the local package. The shared V6
framework owns article content and the required semantic review; this file covers
identity, artifacts, and delivery markers.

1. Identify the exact source Markdown, package directory, selected assets, and
   current version metadata. Read the full file before editing.
2. Record the revision reason, affected claims, changed assets, and downstream
   artifacts in working notes. Update the evidence ledger when a factual claim
   changes.
3. Preserve candidate assets and provenance. Check every selected image exists,
   matches its caption/alt text, and is either supplied, licensed, or clearly
   generated.
4. Run unslop and the independent semantic prose review on the complete final file.
   Re-read title, subtitle, headings, body, captions, and closing after each fix.
5. Run `Path.home() / "Desktop/Projects/medium-automation/scripts/verify-medium-v6.py"`
   against the final Markdown and record its output. A missing or failed verifier is
   a readiness blocker.
6. Compute SHA-256 for the exact final Markdown and keep the same hash in review
   artifacts, export metadata, and deployment records. Never carry review evidence
   across a hash change.
7. Regenerate the preview from the final Markdown. Verify title, article-specific
   body markers, headings, links, code blocks, lists, and all image references in the
   generated HTML.
8. Verify any public review URL with HTTP status, current body markers, links,
   assets, and deployed commit/head SHA. A 200 shell or worker self-report is not
   sufficient.

External reviewer output may record findings, model, timestamp, input hash, and a
score for comparison. It is evidence, not a V6 acceptance threshold. Do not invent
review artifacts to satisfy a legacy exporter.
