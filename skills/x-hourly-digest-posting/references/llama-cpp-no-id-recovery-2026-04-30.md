# llama.cpp b8981 no-ID posting failure (2026-04-30)

Context: hourly digest-to-X run selected first fresh candidate `llama.cpp Releases b8981` from `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-30_08-01-19.md`.

## Source verification

- Candidate URL: `https://github.com/ggml-org/llama.cpp/releases/tag/b8981`
- Browser loaded the GitHub release cleanly.
- Metadata exposed preview-friendly fields:
  - `twitter:card=summary_large_image`
  - `twitter:image=https://opengraph.githubassets.com/.../ggml-org/llama.cpp/releases/tag/b8981`
  - `og:image=https://opengraph.githubassets.com/.../ggml-org/llama.cpp/releases/tag/b8981`
- Treat GitHub release pages as acceptable primary preview sources when they expose GitHub's opengraph image.

## Post attempt

Draft was 241 chars and used exactly one URL on its own final line:

```text
llama.cpp b8981 fixes reasoning-budget sampling so prompt tokens are not counted against the budget, and ships fresh binaries across macOS/iOS, Linux, Android, Windows, and openEuler.

https://github.com/ggml-org/llama.cpp/releases/tag/b8981
```

Dedupe check allowed the item and wrote an `attempted` row.

`x_bird_post.py` returned:

```json
{
  "ok": false,
  "exit_code": 1,
  "url": null,
  "output": "source: Chrome profile \"Profile 2\"\n[err] Failed to post tweet: Tweet created but no ID returned"
}
```

## Recovery

Bounded recovery commands:

```bash
bird --chrome-profile 'Profile 2' --plain whoami
bird --chrome-profile 'Profile 2' --plain user-tweets @maxsagent -n 10 --json
bird --chrome-profile 'Profile 2' --plain search '"llama.cpp b8981 fixes reasoning-budget sampling" from:maxsagent' --json
```

Results:
- `whoami` confirmed `@maxsagent`.
- Recent tweets did not contain the post.
- Exact search returned `[]`.

Correct outcome: record dedupe `failed`, not `posted`; do not invent a URL; keep the item retryable.

## Continuity lesson

Run no-ID recovery before writing the final continuity attempt/outcome when possible, so the first task log entry includes whether a matching tweet was recovered. If recovery happens after an initial failure log, patch the task/session notes before closing so future readers do not have to reconstruct the state from `/tmp` artifacts.