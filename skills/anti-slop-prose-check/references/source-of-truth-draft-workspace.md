# Locating a Source-of-Truth Article Draft (for gating / editing)

Session: 2026-08-24. Needed the local file to run the anti-slop gate on the DOGE/fax article. It was NOT in `medium-automation/articles/` on the Mac, and not in the Medium RSS feed. It turned out to be a source-of-truth build artifact on the MINI.

## Where drafts live

Source-of-truth article builds are stored on the MINI (the build machine), under the YouTube/video slug:

    ssh mini
    /Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<video-slug>/article-vN.md

Slug pattern: `youtube-<title-slug>-<id>`, e.g. `youtube-government-scam-rules-u4odaxoqrt8`.

Each build dir carries:
- `article-vN.md` — latest draft (highest N wins)
- `article-v<N-1>.md` ... earlier versions (never clobber prior versions)
- `rating-v<N>.json` — multi-LLM / judge score (0-100 scale)
- `version.json`, `state.json`, `workflow.json`
- `evals/` — adversarial review findings

## Getting it onto the Mac to review / gate

    mkdir -p ~/Desktop/Projects/reviews
    scp mini:/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/<video-slug>/article-vN.md ~/Desktop/Projects/reviews/<name>-article-vN.md
    python3 ~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py ~/Desktop/Projects/reviews/<name>-article-vN.md

## Finding the slug when you don't know it

- The Medium RSS feed (`https://medium.com/feed/@max.petrusenko`) shows only recent PUBLISHED posts — a draft mid-review will NOT appear there. Do not use the feed to find an in-progress article.
- Grep `~/.hermes/cache/delegation/` subagent summaries / logs for the article title (the reviewer subagents carry the working slug and paths).
- Or `ssh mini` and grep the article-workspace dir for a distinctive phrase from the draft.

## Gotcha

One build can have many `article-vN.md`. Always copy the HIGHEST N; do not gate/edit a stale early version. The reviewer's "live Medium" wording is about the published copy, not necessarily the latest local draft — confirm which version you're editing against. If a Max-gated rule references the "installed no-ai-slop skill", that skill name does not resolve; the gate lives in the repo module (see gate-enforcement-and-extension.md).
