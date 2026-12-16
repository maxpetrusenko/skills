# Social Poster article-generation controls

This reference documents UI and runtime wiring for Social Poster generation controls.
It is not an article editorial contract. The shared V6 framework at
`Path.home() / "Desktop/Projects/medium-automation/FRAMEWORK.md"` owns research,
reader job, structure, prose, title/subtitle, formatting, and semantic review.

## UI controls

Use a compact quick bar plus one advanced popover. Expose controls only when the
request path honors them, and label provider/model choices as directives when they
are not hard runtime selectors.

Useful per-run or durable settings include:

- requested length or length limit, only when the user supplies one;
- research on/off, with research on as the default for factual new work;
- image source: agent-generated, supplied URL/upload, or none;
- image treatment and provider, clearly labeled as a directive when applicable;
- voice or audience notes supplied by the user;
- output destination: Medium package, internal draft, or review artifact.

Do not expose an old quality score, source-count quota, fixed article template,
summary-block toggle, or required trailing source section as a V6 acceptance control.
Research links belong near supported claims and research notes remain outside the
published body.

## Placement

Expose the same editable settings in `/dashboard/articles/new` and
`/dashboard/articles/settings`. Keep the active file/path context visible in the
article workspace. Persist defaults through the existing settings model only after
checking the current implementation and tests.

## Current implementation surfaces

- `/dashboard/articles/new/page.tsx` loads generation settings and passes them to
  `ArticleAgentChat`.
- `/dashboard/articles/settings/page.tsx` owns durable settings editing through
  `ArticleGenerationSettingsPanel`.
- `src/lib/article-agent/options.ts` normalizes controls and constructs directive
  text; it is not a replacement for the V6 framework.
- `/api/article/settings` handles editable defaults and workspace authorization.
- `/api/article/create` accepts normalized generation settings and context.

Provider/image controls must be forwarded end-to-end before the UI calls them hard
selectors. Do not route article writing through a legacy streamlined endpoint whose
embedded prompt or gates impose retired editorial rules. Use the source skill and
full canonical workflow; keep a directive-only control explicit when an adapter is
not V6-aware.

## Verification

Run the focused settings tests plus the repository's typecheck, lint, and build from
`/Users/maxpetrusenko/Desktop/Projects/social-poster`:

```bash
npx vitest run src/lib/__tests__/article-generation-settings.test.ts
npm run typecheck
npm run lint
npm run build
```

These checks prove control wiring. They do not prove article quality, semantic
review, formatting proof, preview deployment, Medium transfer, or publication.
