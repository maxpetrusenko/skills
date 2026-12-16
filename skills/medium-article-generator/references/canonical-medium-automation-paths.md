# Canonical Medium Automation Paths And Runtime Exposure

## Session learning

The user corrected the Medium/article workflow: the important historical article corpus and automation-to-skill logic are expected to live in local project folders on the main Mac, not only in the currently visible `maxsmacmini` workspace.

Canonical source-of-truth paths named by the user:

- `/Users/maxpetrusenko/Desktop/Projects/medium-automation`
- `/Users/maxpetrusenko/Desktop/Projects/medium-social-distributor`
- `/Users/maxpetrusenko/Desktop/Projects/Medium`

These folders are expected to contain:

- historical finished articles
- article-generation logic
- automation logic for creating skills/articles
- image-generation workflow and API-key/model conventions for article assets

## Runtime pitfall

Do not assume these paths are visible just because the user gives them. Hermes may be running as `/Users/maxsmacmini` or another user and may not expose `/Users/maxpetrusenko` at all.

Before claiming the corpus is missing or before falling back to generic article writing, verify the live filesystem:

```bash
whoami
ls -la /Users
stat /Users/maxpetrusenko/Desktop/Projects/medium-automation
stat /Users/maxpetrusenko/Desktop/Projects/medium-social-distributor
stat /Users/maxpetrusenko/Desktop/Projects/Medium
```

If `/Users/maxpetrusenko` is absent, also check likely mirrors/sync paths:

```bash
ls -la "$HOME/Library/CloudStorage"
ls -la "$HOME/Library/CloudStorage"/*/"Other computers"/*/Desktop 2>/dev/null
find /Users -maxdepth 6 \( -name 'medium-automation' -o -name 'medium-social-distributor' -o -name 'Medium' \) -print 2>/dev/null
```

Use bounded searches; broad `find` or `search_files` over CloudStorage can time out.

## If visible

If `medium-automation` becomes visible, inspect it before drafting or skill creation:

1. Read README/package/config files.
2. Locate article corpus directories and generated article outputs.
3. Locate prompts/frameworks/validators for article generation.
4. Locate image-generation modules and key/model names.
5. Extract durable workflow rules into this skill or a support reference.
6. Keep corpus artifacts in project directories; do not copy full articles into the skill.

## If not visible

If the path is absent in the live runtime:

- State that the current process cannot see it, with the checked user and `/Users` listing.
- Do not say the repo does not exist globally; say it is not mounted/visible to this runtime.
- Ask for or suggest a concrete exposure method only after verification: symlink, rsync/copy, Google Drive sync, or GitHub clone with credentials.

## Known visible fallback from this session

Visible fallback paths found in the `maxsmacmini` runtime:

- `/Users/maxsmacmini/Desktop/Projects/Medium` — symlink to Google Drive old Medium assets/topic folders.
- `/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com` — current website/blog/article precedent.
- `/Users/maxsmacmini/Desktop/Projects/social-poster/src/lib/blog/medium-automation.ts` — bridge contract for `MEDIUM_AUTOMATION_API_URL` and `MEDIUM_AUTOMATION_API_KEY`.
- `/Users/maxsmacmini/Desktop/Projects/social-poster/src/lib/campaigns/image-generation.ts` — Gemini image-generation implementation and env fallback order.
- `/Users/maxsmacmini/Desktop/Projects/social-poster/docs/plans/content-engine-article-agent.md` — article/image automation plan.

## Key names to check by presence only

Never print secret values.

Article generation:

- `OPENAI_API_KEY`
- `BLOG_ARTICLE_MODEL`
- `BLOG_ARTICLE_REVIEW_MODEL`

Medium automation bridge:

- `MEDIUM_AUTOMATION_API_URL`
- `MEDIUM_AUTOMATION_API_KEY`

Image generation:

- `GEMINI_API_KEY`
- `GOOGLE_GENERATIVE_AI_API_KEY`
- `GOOGLE_API_KEY`
- `GEMINI_IMAGE_MODEL`
- `BLOG_IMAGE_MODEL`

Generated image storage:

- `R2_PUBLIC_BASE_URL`
- `R2_ACCESS_KEY_ID`
- `R2_SECRET_ACCESS_KEY`
- `S3_BUCKET_NAME`
- `S3_ENDPOINT_URL`
