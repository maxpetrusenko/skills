# Social Poster article hero images

Session: 2026-05-05, Social Poster Articles FS hero-image action.

## Durable workflow

When adding or repairing article hero generation inside Social Poster:

1. Keep the action scoped to the Articles FS workspace, not the generic post media library.
2. Require an active Markdown article file under the versioned article shape:
   `data/article-workspace/articles/<article-slug>/vNNN/article.md`.
3. Use Gemini/Nano Banana via the Gemini generateContent image endpoint. Prefer configured workspace image provider credentials first, then Gemini provider credential, then env fallback.
4. Default Gemini image model used in this implementation: `gemini-2.5-flash-image-preview` unless overridden by `GEMINI_ARTICLE_IMAGE_MODEL` or `GEMINI_IMAGE_MODEL`.
5. Save generated images under the article-level artifact folder:
   `data/article-workspace/articles/<article-slug>/artifacts/images/hero-vNNN-<timestamp>.<ext>`.
6. Save provenance/eval metadata under:
   `data/article-workspace/articles/<article-slug>/artifacts/evals/hero-image-vNNN-<timestamp>.json`.
7. Insert the markdown image link into the active article immediately after the article title/content line, while preserving YAML frontmatter above it.
8. Replace an existing top hero image instead of stacking duplicate images.

## Implementation pattern

Backend:

- Put server-only runtime/image logic in `src/lib/article-agent/hero-image.ts`.
- Add an authenticated route like `src/app/api/article/fs/hero-image/route.ts` using `requireApiWorkspaceEditor()`.
- Return updated article text, image openRef/path, eval openRef/path, provider/model/contentType, and markdown image string.
- Parse Gemini responses for both `inlineData` and `inline_data` shapes.
- Use `generationConfig.responseModalities = ["TEXT", "IMAGE"]`.

Frontend:

- Add a compact action in `ArticleWorkspaceTextPanel` only for editable article markdown files.
- Label it clearly as a Gemini/Nano Banana hero action; do not add broad image-dashboard chrome.
- After success, update the editor text from the API response and reload the workspace tree so artifacts appear immediately.

## Tests to keep

Add/maintain focused unit tests for markdown insertion:

- inserts hero after first article title/content line
- preserves YAML frontmatter above title and hero
- replaces an existing top hero image instead of duplicating it

Run the normal gates:

```bash
npm test -- src/lib/__tests__/article-hero-image.test.ts
npm run lint
npm run typecheck
npm run build
npm test
```

## Pitfalls

- Do not insert the hero on line 2 blindly when the file has YAML frontmatter; “second line” means second visible article line after title/content, not inside metadata.
- Do not save generated images into `vNNN/` unless intentionally version-local. The current agent-readable shape keeps shared article artifacts at `<article-slug>/artifacts/...`.
- Do not stack multiple top hero images; future agents should see the current hero, with older image attempts preserved as artifacts/eval JSON.
- Do not assume all Gemini SDKs return identical casing; handle REST `inlineData` and snake-case variants.
