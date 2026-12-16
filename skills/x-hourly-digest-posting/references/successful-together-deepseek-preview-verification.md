# Successful Together AI / DeepSeek V4 Pro digest-to-X run

Date: 2026-04-29 20:57 EDT
Task: `2026-04-28-digest-to-x-hourly`

## Candidate

- Digest file: `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-29_18-01-37.md`
- First fresh candidate: Together AI Blog — `DeepSeek-V4 Pro now available on Together AI`
- Dedupe key: `aidigest:2026-04-29_18-01-37:together ai blog:deepseek v4 pro now available on together ai`
- Source URL: `https://www.together.ai/blog/deepseek-v4-pro-now-available-on-together-ai`

## Source verification

Browser load succeeded. Page was an official primary source, not commentary/aggregation.

Metadata inspection via browser console found:

```json
{
  "canonical": "https://www.together.ai/blog/deepseek-v4-pro-now-available-on-together-ai",
  "title": "DeepSeek-V4 Pro now available on Together AI",
  "og:title": "DeepSeek-V4 Pro now available on Together AI",
  "og:description": "DeepSeek-V4 Pro is now available on Together AI with 512K context, controllable reasoning modes, and cached-input pricing for long-context reasoning workloads like code agents, document intelligence, and research synthesis.",
  "og:image": "https://cdn.prod.website-files.com/69654e88dce9154b5f12070c/69f22fc85bbbad38a50e5b4c_OG-image_20260429_BLOG_DSV4_2026%20(1).png",
  "twitter:card": "summary_large_image"
}
```

This met the preview-card requirement.

## Post text

264 characters, exactly one URL on its own final line:

```text
Together AI now serves DeepSeek V4 Pro with a 512K context window, controllable reasoning modes, and cached-input pricing. Useful for long-context agents, codebases, and document workflows.

https://www.together.ai/blog/deepseek-v4-pro-now-available-on-together-ai
```

## Commands/results

Pre-post dedupe check:

```json
{
  "allowed": true,
  "channel": "x",
  "kind": "ai_digest",
  "dedupe_key": "aidigest:2026-04-29_18-01-37:together ai blog:deepseek v4 pro now available on together ai",
  "post_hash": "b0970f7a3edd93a3"
}
```

Posting helper:

```json
{
  "ok": true,
  "exit_code": 0,
  "url": "https://x.com/i/status/2049654288226406799"
}
```

Post-post dedupe recheck returned `allowed: false`, `reason: dedupe_key_seen_recently`; exit code was `2`, which is expected for a duplicate block.

## Browser verification

Navigating to `https://x.com/i/status/2049654288226406799` first showed a login/sign-up shell, then a full snapshot exposed the public post. The snapshot included:

- intended copy under `@maxsagent`
- source card text: `together.ai DeepSeek-V4 Pro now available on Together AI`
- `From together.ai`
- timestamp: `8:57 PM · Apr 29, 2026`

Lesson: a public X status page can briefly look unauthenticated/empty. Take a second/full snapshot before deciding preview verification failed.

## Continuity cleanup

The explicit session id was `digest-to-x-20260430T005702Z`.

After `session-open`, the created session file contained placeholder `...` bullets. The run patched them out before finishing and added concrete timeline/artifact lines. Also, `task-open --status active` on an existing task did not change visible `Status: blocked`; the task file was manually patched to `Status: active` to keep future readers from seeing stale status.
