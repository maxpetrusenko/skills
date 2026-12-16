# OpenSEO daily scan note — Hermes Atlas meta-description fallback (2026-05-19)

## Context

Daily OpenSEO project-value scan selected `hermes-ecosystem / Hermes Atlas` on the Mac mini:

- Repo path: `/Users/maxsmacmini/.hermes/apps/hermes-ecosystem-trials/hermes-ecosystem`
- Public URL: `https://hermesatlas.com/`
- OpenSEO/DataForSEO path was blocked because no `DATAFORSEO_API_KEY` was found locally, on the mini, or via local Doppler `api_keys/dev`; free static SEO/GEO audit was used.

## Probe pattern that worked

For static site/GEO audits, do not stop at the homepage. Fetch:

- `/`
- `/robots.txt`
- `/sitemap.xml`
- `/llms.txt`
- `/llms-full.txt`

Then parse the sitemap and sample/fetch all listed HTML URLs when the sitemap is small enough. Extract status, title, canonical, H1, JSON-LD count, and meta-description length. This catches template-level long-tail problems that homepage-only audits miss.

## Finding

Hermes Atlas had good machine-readable plumbing:

- Homepage: 200
- `robots.txt`: 200
- `sitemap.xml`: 200
- `llms.txt`: 200
- `llms-full.txt`: 200
- Sitemap: 130 URLs fetched, 130/130 returned 200

But 34 project pages had `<meta name="description">` under 70 characters. Example:

- `https://hermesatlas.com/projects/NousResearch/hermes-agent`
- Description length: 29
- Description: `The agent that grows with you`

Repo source confirmed the template cause in `scripts/build-pages.js:588-590`:

```js
const desc = escapeHtml(
  (meta.description || repo.description).slice(0, 160)
);
```

## Reusable recommendation

When a generated directory/project catalog uses upstream GitHub descriptions directly, add a templated fallback for short descriptions rather than editing individual generated HTML pages.

Suggested pattern:

```js
function projectMetaDescription(repo, meta) {
  const raw = (meta.description || repo.description || "").trim();
  if (raw.length >= 80) return raw.slice(0, 160);
  return `${repo.name} is a ${repo.category} project in the Hermes Agent ecosystem: ${raw}. View summary, README, related tools, and live GitHub metadata.`.slice(0, 160);
}
```

Then use that function for `description`, `og:description`, and `twitter:description` so SERP/social/LLM snippets stay consistent.

## Why it matters

This is a high-leverage static SEO/GEO fix: one generator patch improves dozens of long-tail project pages without paid SEO APIs, routing changes, or production mutations.
