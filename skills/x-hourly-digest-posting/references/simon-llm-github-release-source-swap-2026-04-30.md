# Simon llm release: source swap to GitHub release (2026-04-30)

Context: hourly AI digest-to-X run for first fresh candidate from `/Users/maxsmacmini/.hermes/cron/output/3946ba7da037/2026-04-30_08-01-19.md`.

Candidate:
- Title: `llm 0.32a1`
- Digest URL: `https://simonwillison.net/2026/Apr/29/llm-3/#atom-everything`
- Dedupe key: `aidigest:2026-04-30_08-01-19:simon willison:llm 0 32a1`

Finding:
- Simon Willison's blog page was primary-ish commentary/release note, but exposed only `twitter:card=summary` and no `og:image`/`twitter:image`.
- The page linked directly to the upstream GitHub release: `https://github.com/simonw/llm/releases/tag/0.32a1`.
- The GitHub release was the better final source: primary, exact release artifact, and preview-friendly with GitHub `og:image`, `twitter:image`, and `summary_large_image`.

Post text used:
```text
llm 0.32a1 fixes a 0.32a0 regression where tool-calling conversations weren’t correctly restored from SQLite. Worth upgrading if you rely on saved conversation history with tools.

https://github.com/simonw/llm/releases/tag/0.32a1
```

Result:
- `x_post_dedupe.py check` allowed the post.
- Recorded `attempted`, posted via `x_bird_post.py`, got `ok=true` and `https://x.com/i/status/2049910915793821891`.
- Recorded `posted` and rechecked dedupe; it returned `allowed=false` / `dedupe_key_seen_recently`.
- Public X page showed intended text plus GitHub card.

Reusable lesson:
- For Simon Willison `llm` release digest items, inspect the blog page links before skipping for weak preview metadata. The linked GitHub release is often the best primary/preview-friendly source.
- Do not treat a Simon blog release note as weak-source failure until the linked GitHub release/repo has been inspected for `og:image`/`twitter:image`.
