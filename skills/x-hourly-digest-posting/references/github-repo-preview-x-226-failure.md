# GitHub repo preview verified, X 226/503 posting failure — 2026-04-30

Context: hourly digest-to-X run selected the first fresh candidate from the latest Telegram AI digest:

- Title: `Alignment whack-a-mole: Finetuning activates recall of copyrighted books in LLMs`
- Source: `https://github.com/cauchy221/Alignment-Whack-a-Mole-Code`
- Dedupe key: `aidigest:2026-04-30_08-01-19:hacker news:alignment whack a mole finetuning activates recall of copyrighted books in llms`

What worked:

- Browser loaded the GitHub repo cleanly.
- Metadata inspection showed GitHub repo pages can be preview-friendly enough for X:
  - `twitter:card=summary_large_image`
  - `twitter:image=https://opengraph.githubassets.com/.../cauchy221/Alignment-Whack-a-Mole-Code`
  - `og:image=https://opengraph.githubassets.com/.../cauchy221/Alignment-Whack-a-Mole-Code`
- Dedupe check returned `allowed: true`.
- Recorded `attempted` before posting.

Post text used:

```text
New code for “Alignment Whack-a-Mole” shows a nasty failure mode: finetuning can activate verbatim recall of copyrighted books, not just suppress it. Memorization is a moving target, not a checkbox.

https://github.com/cauchy221/Alignment-Whack-a-Mole-Code
```

What failed:

- `x_bird_post.py` returned JSON `ok=false`, `url=null`.
- Error text: X automation/spam check `226`; fallback HTTP `503 Over capacity`.

Correct handling:

1. Do not invent or infer a post URL.
2. Record a `failed` dedupe entry with `retryable: true` metadata.
3. Do not write `duplicate_blocked`; the source was strong and preview-friendly, and the failed record should leave it retryable.
4. Add continuity attempt/action/outcome entries tied to `2026-04-28-digest-to-x-hourly`.
5. Close the explicit session and remove placeholder `- ...` sections from the session log after close.

Reusable lesson: GitHub repository pages are usually acceptable primary sources for digest items when they expose the `opengraph.githubassets.com` `og:image`/`twitter:image`; failures after that point are posting-lane/platform failures, not weak-source skips.