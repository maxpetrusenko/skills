# Per-project share pages on an existing public site

Use when Max needs a quick, stable URL for a shareable artifact while a richer/permanent structure is being created.

## Pattern learned

1. **Give the currently verified URL first.** If a temporary tunnel/page is live, hand Max that URL immediately so he can share now.
2. **Run permanent-URL work in parallel.** Do not block the user on DNS/deploy investigation when a working link exists.
3. **Prefer existing canonical paths before new subdomains.** If the main production site is already deployed and verified, a route like `/ailab/nadia` is usually lower-risk than creating `ailab.example.com`: no DNS/custom-domain/SSL wait, no host-aware metadata complexity, and no separate deploy surface.
4. **Do not invent content provenance.** For research/lesson artifacts, verify with tools and cite official docs/GitHub/research/community links. Clearly label unsupported sources (e.g. Reddit pages found but not scraped) as discovery signals only.
5. **Create an index + leaf route.** For reusable sharing, add both `/project-class` and `/project-class/recipient-or-slug` so future pages have a home.
6. **Add sitemap entries for public leaf pages** when the route should be discoverable or persistent.
7. **Use the repo’s fallback deployment path when local production credentials are not available.** If the repo has a GitHub Actions/manual deploy workflow with secrets, push the isolated change and trigger the workflow rather than trying to recover or expose local secrets.
8. **Verify the public custom domain, not just the deploy action.** Fetch the final URL and check for expected markers, redirects, and sitemap inclusion.

## Verification shape

- Build/typecheck/lint/test passes, or failures are scoped and fixed when safe.
- Live URL returns `200` on the canonical host.
- Bare/apex short URL redirects or resolves as expected.
- Page contains artifact-specific markers (title, source section, transcript/content marker).
- Sitemap includes the route if indexed.

## Pitfalls

- Creating a new subdomain because it sounds cleaner when a path route would ship faster and safer.
- Telling Max “I’ll make the URL” without first giving the currently working share URL.
- Treating a successful deploy workflow as proof; always fetch the live custom-domain page.
- Summarizing research/lesson content without tool-backed provenance when the user asked for Reddit/X/GitHub/source support.
