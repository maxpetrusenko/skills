# Granite 4.1 digest post blocked by X daily limit 344

Session: 2026-04-30 02:56 UTC
Task: `2026-04-28-digest-to-x-hourly`
Digest: `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-29_18-01-37.md`
Candidate: Hugging Face Blog — `Granite 4.1 LLMs: How They’re Built`
Source URL: `https://huggingface.co/blog/ibm-granite/granite-4-1`
Dedupe key: `aidigest:2026-04-29_18-01-37:hugging face blog:granite 4 1 llms how they re built`

## What worked

- Browser inspection of the Hugging Face source succeeded.
- The page was primary enough for the digest item: a Hugging Face/IBM Granite blog post with IBM Granite links.
- Metadata was preview-friendly:
  - canonical: `https://huggingface.co/blog/ibm-granite/granite-4-1`
  - `og:image`: `https://cdn-thumbnails.huggingface.co/social-thumbnails/blog/ibm-granite/granite-4-1.png`
  - `twitter:image`: same CDN thumbnail
  - `twitter:card`: `summary_large_image`
- Dedupe check returned `allowed: true`.
- An `attempted` dedupe record was written before posting.

## Post text attempted

```text
IBM released Granite 4.1, a dense Apache 2.0 LLM family (3B/8B/30B) trained on ~15T tokens with up to 512K context. The 8B instruct model reportedly matches or beats the earlier 32B-A9B MoE.

https://huggingface.co/blog/ibm-granite/granite-4-1
```

Length: 243 chars.

## Failure transcript

`x_bird_post.py` returned JSON with `ok=false` and no URL:

```json
{
  "ok": false,
  "exit_code": 1,
  "url": null,
  "output": "source: Chrome profile \"Profile 2\"\n[err] Failed to post tweet: Authorization: You have reached your daily limit for sending Tweets and messages. Please try again later. (344) (344)"
}
```

## Correct handling

- Treat this as a posting failure, not a weak-source skip and not a duplicate.
- Record `status=failed` in `x_post_dedupe.py` after the attempted record.
- Do **not** mark the item posted and do **not** invent a post URL.
- Do **not** write a companion `duplicate_blocked` record for daily-limit failures; failed records are intentionally retryable after the X limit resets.
- Continuity outcome should say the source/dedupe path worked, while posting failed due to X daily Tweet/message limit `344`.

## Continuity hygiene note

This run also cleaned the explicit session log placeholders after close. If a cron session creates scaffolding (`...`) in Linked tasks/Decisions/Artifacts, replace it in the same run with the real task ID and artifacts so weekly rollups do not inherit low-signal placeholders.
