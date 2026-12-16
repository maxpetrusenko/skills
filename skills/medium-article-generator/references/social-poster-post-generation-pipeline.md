# Social Poster post/article generation pipeline notes

Captured from a Social Poster inspection session around RSS/image posts and article FS migration.

## Current source locations to check

Local Social Poster project:

- `/Users/maxpetrusenko/Desktop/Projects/social-poster`
- Article FS UI/API/library:
  - `src/app/dashboard/articles/page.tsx`
  - `src/components/articles/article-workspace.tsx`
  - `src/app/api/article/workspace/route.ts`
  - `src/lib/article-agent/workspace.ts`
  - `scripts/import-medium-article-workspace.mjs`

Mini/maxiclaw article sources observed:

- `/Users/maxsmacmini/Desktop/Projects/Medium` exists and mostly contains historical Medium images/assets, not guaranteed full article Markdown bodies.
- `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs` exists and has article CMS/source material:
  - `lib/cms/articles.ts`
  - `lib/cms/article-backlog.ts`
  - `lib/api/medium.ts`
  - `public/images/article-covers/medium-*.svg`
- `/Users/maxsmacmini/Desktop/Projects/medium-generator` and `/Users/maxsmacmini/Desktop/Projects/medium-automation` were not present on mini in this session. Re-check before relying on this because machines drift.

## Article FS target shape

For Social Poster, preserve article evolution for future agents, not only final drafts. Preferred shape:

```text
article-fs/
  articles/
    <slug>/
      v001/
        article.md
        metadata.json
        artifacts/
          images/
          sources/
          evals/
          prompts/
          diffs/
          logs/
          notes/
          original/
      v002/
        ...
  skills/
  gbrain/
```

The key product goal is agent-readability: a future agent should understand how article thinking, sourcing, image selection, evaluation, and writing style evolved across versions.

## RSS/post generation pitfall

Bad Social Poster outputs were caused by title-regurgitation template captioning, not only weak source selection. Symptoms seen in local SQLite posts:

- Content starts with the exact long headline, then a generic/incoherent sentence.
- Reddit summaries include noise such as `submitted by /u/... [link] [comments]`.
- Media can become a local screenshot URL (`http://localhost:3000/api/screenshots/...`) which is unsafe for external publishing.

Files involved:

- `src/app/api/post-generation/rss/route.ts` uses `writePostCaption(...)` from `src/lib/pipeline/script-writer.ts` for dashboard generation.
- `src/lib/pipeline/runners/image-post.ts` may also use `writePostCaption(...)` for scheduled image posts.
- Better writer exists at `src/lib/pipeline/human-post-writer.ts` as `draftHumanPostContent(...)`.

Patch direction:

1. Replace template-only `writePostCaption(...)` calls in RSS/dashboard and scheduled image-post paths with `draftHumanPostContent(...)`, or use it first with a safe fallback.
2. Preserve source context in the prompt: title, link, summary, sourceName, publishedAt, platform, and Max/Hermes perspective requirements.
3. Filter garbage RSS summaries before prompting; do not let `[link] [comments]` or title-only summaries become the whole post.
4. Never persist/publish localhost media URLs for external platforms unless they are transformed to a public/proxied URL first.

## Image handling pitfall

Social Poster already has verified image helpers in `src/lib/pipeline/feed-engine.ts`:

- `resolveStoryImageUrl(...)`
- `verifySourceImageUrl(...)`
- `resolveVerifiedOpenGraphImage(...)`

Do not bypass these with raw `fetchOpenGraphImage(...)` when selecting post media. Prefer verified OG/source images and reject tiny/invalid/non-image URLs.

Candidate/dashboard code to inspect:

- `src/lib/dashboard/candidates.ts`

Look for patterns like:

```ts
story.imageUrl ?? await fetchOpenGraphImage(story.link)
```

Prefer the verified resolver instead.

## Verification notes

After patching this class of issue:

- Query recent `pipeline_runs`, `posts`, and `candidate_cache` rows in `data/social-poster.db` to inspect real output quality.
- Run focused typecheck/build, but beware existing unrelated dependency/type noise in this repo. Distinguish errors introduced by your patch from baseline errors.
- If a patch stops midway, do not leave `image-post.ts` with `writePostCaption` removed from imports while call sites still reference it; that creates a real missing-symbol compile error.
