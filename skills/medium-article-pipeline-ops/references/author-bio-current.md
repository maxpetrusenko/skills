# Medium author bio — current source of truth (verified 2026-08-26)

## TL;DR
`medium-automation/bio.md` is STALE. It still holds the OLD bio and is not what's
being added to current articles. When Max asks "show me the bio" or when writing the
ending/bio, do NOT present bio.md as the current bio. Grep the NEWEST
`articles/<slug>/article-medium.md` for the bio actually in use:
`grep -n "writes about" <newest-article>`.

## The two discovered bio variants (both currently live in real articles)

[A] Substack variant — e.g. `articles/youtube-google-interface-reality-9oq5vaybgv0/article-medium.md`

Max Petrusenko writes about AI agents, safety controls, and the incentives that decide whether powerful tools stay usable; follow on [Medium](https://medium.com/@max.petrusenko), [X](https://x.com/petrusenko_max), or [Substack](https://maxpetrusenko.substack.com/).

[B] LinkedIn variant — e.g. `articles/agent-personas-evidence-graphs/article-medium.md` and `articles/smm-agent-draft-before-publish/article-medium.md`

Max Petrusenko writes about AI agents, safety controls, and the incentives that decide whether powerful tools stay usable. Follow him on [Medium](https://medium.com/@max.petrusenko), [X](https://x.com/petrusenko_max), or [LinkedIn](https://www.linkedin.com/in/max-petrusenko-40574b4a).

A third older-ish variant (`writes about AI, development, and trust systems`) appears in `articles/clawdbot-first-ai-agent-that-works/article-medium.md`.

## Why this exists
`medium-automation/bio.md` holds the old "works remotely ... Cryptobase ... spirituality and mysticism ... Twitter" bio.
That text was backfilled into ~30 older articles by `scripts/add-bio-to-articles.js`. The newer
"writes about AI agents, safety controls" bio is injected inline in the newest article files and lives
in NO config/skill/bio file — so a future agent can't discover it from bio.md alone.

Confirm which link-variant the user wants before editing. No canonical single-source file currently
defines the current bio; report the discrepancy and ask (Substack vs LinkedIn) rather than assuming.
