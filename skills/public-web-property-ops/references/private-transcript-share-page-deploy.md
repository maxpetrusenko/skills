# Private transcript share-page deployment pattern

Use when turning a private meeting/transcript into a shareable web page on a public domain.

## Source handling

- Identify the exact source layer before editing: local file, remote DB, transcript service, Notion page, or generated placeholder.
- When multiple candidate transcript windows exist, group by conversation/session ID and compare time range + sample content before selecting one.
- If a candidate contains credential, login, family, account, or personal logistics content, do not publish it. Use only public-safe professional lessons.
- Keep raw transcript files local/private. The public page should usually be a summary, not a transcript dump.
- State the source class on-page without exposing private IDs or raw paths, e.g. “Bee-recorded AI Lab conversation from the 2–4 PM window.”

## Page update pattern

- Replace placeholder/correction text with verified content; remove stale “do not share” wording.
- Update the index/card that links to the share page; stale index text is easy to miss.
- For private-ish/shareable pages, keep `noindex: true` and leave the specific page out of sitemap; it is still OK for the parent/index route to track the page file for `lastModified`.
- Hide generic/global route heroes if they produce wrong labels like `Ailab` above a bespoke share page.

## Verification/deploy pattern

- Run lint/build locally.
- If local deploy scripts fail only because Cloudflare deploy credentials are absent, separate that from code/build correctness.
- Commit and push the verified change.
- If Cloudflare Pages does not auto-deploy from push, trigger the documented GitHub fallback workflow and wait for it.
- Final proof is the live custom domain, not the commit, local build, preview URL, or workflow success alone.
- Verify both positive and negative needles:
  - New content present, e.g. page title and summary phrase.
  - Old placeholder/stale content absent.

## Red flags

- Publishing raw transcript text with private names, passwords, account setup, family logistics, or credit-card/payment discussion.
- Declaring deploy complete after `git push` while the custom domain still serves the old page.
- Treating a missing local `CLOUDFLARE_API_TOKEN` as a source/build failure. It is a deploy-environment issue; use the configured fallback path when available.
