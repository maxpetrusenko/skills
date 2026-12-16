# OpenAI Goblins digest post: verified source, no-ID posting failure

Date: 2026-04-30
Task: `2026-04-28-digest-to-x-hourly`
Run id: `2026-04-30-0855-digest-to-x-openai-goblins`

## Candidate

- Digest item: OpenAI News — `Where the goblins came from`
- Dedupe key: `aidigest:2026-04-30_08-01-19:openai news:where the goblins came from`
- Candidate URL: `https://openai.com/index/where-the-goblins-came-from`
- Canonical URL resolved by metadata fetch: `https://openai.com/index/where-the-goblins-came-from/`

## Source verification path

1. Browser/gstack navigation to the OpenAI article hit Cloudflare (`Just a moment...`).
2. Rotated to terminal `urllib.request` with a normal browser-ish User-Agent.
3. `urllib` fetched the page successfully and exposed preview-friendly metadata:
   - `title`: `Where the goblins came from | OpenAI`
   - `og:title`: `Where the goblins came from`
   - `og:description`: `How goblin outputs spread in AI models: timeline, root cause, and fixes behind personality-driven quirks in GPT-5 behavior.`
   - `og:image`: `https://images.ctfassets.net/kftzwdyauwt9/4VaLYtAwgfUg82VF32O2gz/834e00a334c85794f329b2cb534e7a23/Goblins-SEO.jpg?w=1600&h=900&fit=fill`
   - `twitter:image`: same image
   - `twitter:card`: `summary_large_image`

Useful pattern: for OpenAI pages, browser Cloudflare does not necessarily mean source verification is blocked. Try terminal HTML metadata fetch before skipping.

## Draft used

```text
OpenAI traced how “goblin mode” outputs spread through GPT-5: personality tweaks amplified quirks across models. Useful postmortem on why behavior fixes need evals, not just vibes.

https://openai.com/index/where-the-goblins-came-from/
```

Length: 235 characters.

## Dedupe and posting outcome

- `x_post_dedupe.py check` returned `allowed: true`.
- Recorded `attempted` in `x_post_dedupe.jsonl`.
- `x_bird_post.py --text ...` returned:

```json
{
  "ok": false,
  "exit_code": 1,
  "url": null,
  "output": "source: Chrome profile \"Profile 2\"\n[err] Failed to post tweet: Tweet created but no ID returned"
}
```

## Recovery check

Followed the no-ID checklist:

```bash
bird --chrome-profile 'Profile 2' --plain whoami
bird --chrome-profile 'Profile 2' --plain user-tweets @maxsagent -n 10 --json
```

- Account: `@maxsagent`
- Latest 10 tweets did not include the OpenAI Goblins post.
- Correct final state: record `failed`, no post URL, do not claim success.

## Continuity details

- Wrote task attempt with result `failed`.
- Wrote structured outcome with session id `2026-04-30-0855-digest-to-x-openai-goblins`.
- Closed session and removed placeholder `...` sections from linked tasks/artifacts.
