# Hugging Face eval-costs post attempt: preview OK, X 226/503, tee masking

Date: 2026-04-29 21:55 EDT
Task: `2026-04-28-digest-to-x-hourly`
Run/session: `2026-04-29-digest-to-x-20260430T015540Z`

## Candidate

- Title: `AI evals are becoming the new compute bottleneck`
- URL: `https://huggingface.co/blog/evaleval/eval-costs-bottleneck`
- Dedupe key: `aidigest:2026-04-29_18-01-37:hugging face blog:ai evals are becoming the new compute bottleneck`

## Source verification

The Hugging Face blog page was an official/primary source and exposed preview-friendly metadata:

```json
{
  "canonical": "https://huggingface.co/blog/evaleval/eval-costs-bottleneck",
  "ogImage": "https://cdn-uploads.huggingface.co/production/uploads/6413251362e6057cbb6259bd/ukJJW86oJu36zOJwqZJBG.png",
  "twitterCard": "summary_large_image",
  "twitterImage": "https://cdn-uploads.huggingface.co/production/uploads/6413251362e6057cbb6259bd/ukJJW86oJu36zOJwqZJBG.png"
}
```

Dedupe check returned `allowed: true`, and an `attempted` record was written before posting.

## Draft used

```text
AI evals are hitting a compute wall: $40K for HAL’s agent rollouts and $2,829 for one GAIA run on a frontier model. The bottleneck is shifting from training to measuring models reliably.

https://huggingface.co/blog/evaleval/eval-costs-bottleneck
```

Length: 246 chars.

## Failure

`x_bird_post.py` returned JSON with `ok=false`:

```json
{
  "ok": false,
  "exit_code": 1,
  "url": null,
  "output": "source: Chrome profile \"Profile 2\"\n[err] Failed to post tweet: Authorization: This request looks like it might be automated. To protect our users from spam and other malicious activity, we can't complete this action right now. Please try again later. (226) (226) | fallback: HTTP 503: {\"errors\":[{\"message\":\"Over capacity\",\"code\":130}]}"
}
```

Recorded `failed` in the dedupe ledger and continuity outcome. No posted URL was claimed.

## Pitfall learned

The command was run as:

```bash
python3 ~/.hermes/scripts/x_bird_post.py --text "$POST_TEXT" | tee /tmp/x_bird_post_${RUN_ID}.json
```

Without `set -o pipefail`, the shell command exit code was `0` because `tee` succeeded even though the helper JSON said `ok=false` / `exit_code=1`. Future runs should either enable `pipefail` or, better, always parse the saved JSON and key off `ok` + `url`, not the shell pipeline exit code.
