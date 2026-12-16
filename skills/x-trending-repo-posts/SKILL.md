---
name: x-trending-repo-posts
description: Create concise but interesting X posts about trending/open-source repos by combining a Tom-Dörr-style hook with a few grounded details from the repo.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, social-media, github, repos, content, curation]
---

# x trending repo posts

Use this when:
- the user wants to post about an open-source repo on X
- the user wants more agent-related tools, frameworks, and infrastructure posts, currently around 2-4 findings/day
- the inspiration is short discovery-style accounts like Tom Dörr plus MaxBlade-style urgent practical operator takes
- the goal is to be slightly more interesting/substantive than a bare link drop
- you need a repeatable format for repo-curation posts
- a scheduled/cron repo-posting run provides fresh GitHub candidates and requires dedupe, posting, and continuity logging

## Core pattern

Tom Dörr's effective pattern is:
1. one-line hook
2. one screenshot/image
3. one link
4. almost no explanation

Examples of the style shape:
- "JSON data visualization tool"
- "3Blue1Brown's animation code is public"
- "Open source prediction market engine"

Why it works:
- very low cognitive load
- easy to scan in-feed
- sounds like discovery, not promotion
- the image does much of the persuasion
- easy for others to repost or quote-post

## Recommended Hermes adaptation

Keep the simplicity, but add a little more substance.

Best default structure:
1. short repo/category hook
2. one plain-English line for why it matters
3. one line with 2 concrete proof points
4. one line for who should care or what it unlocks
5. raw repo link

Target length before the link:
- usually 35–60 words
- do not bloat past that unless the user explicitly wants a longer mini-review

This is the sweet spot:
- more interesting than Tom's ultra-short posts
- still scrollable and native to X

## Writing rules

Do:
- lead with what it is, not with praise
- use concrete repo facts: stars, license, demo, use case, architecture, benchmarks, notable users
- make it feel like "found this, worth a look"
- keep the tone calm and observant
- prefer one attached screenshot or card

Do not:
- write hype like "insane", "crazy", "game-changing"
- write generic fluff like "super cool project"
- make it sound like a launch thread unless it is one
- over-explain implementation details in the main post
- stuff multiple repos into one post by default

## Research workflow

### 1. Verify the repo itself
Use browser or raw fetches to confirm the linked repo before writing.

Gather at minimum:
- repo name
- one-sentence tagline/description
- stars/forks if visible
- license if visible
- 2–4 concrete facts from README/about/sidebar
- whether there is a demo, staging instance, classroom/company usage, benchmark, or notable implementation detail

Good fallback when GitHub UI is awkward:
- browser on the repo page for title, stars, forks, topics
- `curl` the raw README from `raw.githubusercontent.com/.../README.md`

### 2. Check the post image/screenshot
If the source post has an attached image, inspect it.
Often the screenshot reveals the actual repo identity and visual proof even when the post text is sparse.

### 3. Draft multiple variants
A good default set:
- A: simplest / safest
- B: more concrete and stats-backed
- C: slightly more conceptual / audience-targeted

## Template

Use this shape:

`[short repo hook]`

`[plain-English why this is interesting]`
`It has [fact 1] and [fact 2].`

`Worth a look if you're into [audience/use case].`

`[repo link]`

## Example from live finding

Repo:
- openpredictionmarkets/socialpredict

Grounded facts verified live:
- tagline: "The open prediction market engine for everyone"
- 175 stars
- 59 forks
- MIT licensed
- self-hostable / easy to deploy positioning
- customizable economics docs
- public staging/demo mention: BrierFoxForecast
- used by Kenyon College in a political science course

Good resulting post shapes:

### Version A
Open-source prediction market engine.

SocialPredict is a self-hostable prediction market platform with customizable economics, a live staging instance, and even a real classroom use case at Kenyon College.

Feels like solid infra if you want forecasting markets without building everything from scratch.

github.com/openpredictionmarkets/socialpredict

### Version B
Self-hostable prediction market infra.

SocialPredict is MIT-licensed, has 175 stars, supports custom market economics, and already has a public demo plus academic usage.

Interesting project if you've wanted to experiment with forecasting markets without starting from zero.

github.com/openpredictionmarkets/socialpredict

## Heuristics for what details to pick

Prefer details in this order:
1. what the repo is
2. why it matters
3. one visible proof point from the product/repo
4. one credibility signal

Strong proof points:
- public demo/staging link
- real users or institutions
- unusual architecture or capability
- permissive license
- active recent development
- concrete adoption numbers if visible

## Scheduled/dedupe posting workflow

Use this stricter path for cron-style runs where the prompt provides candidate repos, dedupe keys, and asks to post exactly one item:

1. Choose the strongest candidate by relevance to the requested lane first (for Max's current repo lane: AI agents, coding agents, model/tooling/browser/memory/context/MCP/operator workflows). Strongly prefer projects that just launched, were just open-sourced, are newly trending, or have a concrete strong update/release today. Use stars-today/recent push/release notes as freshness signals; use total stars only as credibility, not the main reason to post.
2. Before doing bounded hands-on work, run the formal dedupe check for the chosen candidate even if the pre-run script calls it fresh. The local checker blocks recent `attempted` rows as well as `posted`, so a prior bird failure can make a repo unpostable for the dedupe window. If the top candidate is blocked and the cron prompt says to post exactly one fresh item from a list, move to the next strongest on-lane candidate; if fallback is not explicit/implied, skip. See `references/repo-cron-dedupe-attempted-blocks.md`.
3. Verify the chosen repo with GitHub API/browser/raw README before drafting: description, stars/forks, license, README facts, install/demo/use-case details.
4. Do a bounded hands-on evaluation when safe and relevant:
   - clone/read in a temp directory, never inside Max's project repos
   - prefer non-invasive checks: release notes, README quickstart, `--help`, dry-run/demo commands, tests that do not need secrets
   - avoid global installs, daemon starts, paid API calls, credential prompts, destructive commands, or writes outside the temp dir unless Max explicitly asks
   - if the tool is actually installed/ran, include one honest feedback point in the X post: "installed it", "ran the CLI", "quickstart worked", "rough edge: ..."
   - if evaluation shows weak signal, skip the post rather than manufacturing praise
   - if you only inspected docs/README, do **not** imply hands-on use
5. Draft under 280 characters when the instruction says this is a single X post. Include exactly one GitHub URL.
6. Prefer URLs with a real preview card/OG image. For GitHub repo posts, verify `og:image` or `twitter:image` before posting when practical; skip or choose another candidate if the link is text-only and the user asked for visual/OG posts.
7. Run the dedupe check again with the final post text immediately before posting if the earlier check used placeholder/partial text:
   ```bash
   python3 ~/.hermes/scripts/x_post_dedupe.py check \
     --kind repo \
     --dedupe-key '<dedupe_key>' \
     --post-text "$POST_TEXT"
   ```
8. If dedupe blocks the candidate at final check time, do **not** post it. Record `duplicate_blocked`/`skipped_duplicate` as appropriate and report the skip plainly.
9. If allowed, record `attempted`, post with:
   ```bash
   bird --chrome-profile "Profile 2" --plain tweet "$POST_TEXT"
   ```
10. Parse the posted X URL from `bird` output. Only then record `status=posted`; if `bird` fails or returns no usable status URL, record `status=failed`.
   - Known failure mode: X may reject `bird` with automation challenge code `226` and/or fallback `HTTP 503` over-capacity. In that case, do **not** claim success or retry blindly; record `failed` with the bird status/output metadata and report the failure reason plainly. See `references/bird-x-post-failures.md`.
   - Known failure mode: `bird` may print `Failed to post tweet: Tweet created but no ID returned`. Treat this as failed unless a profile/search verification finds the tweet and yields a usable status URL. Do **not** retry blindly; the tweet may have been accepted server-side even though no ID was returned. For exact verification commands and a real failure transcript, see `references/bird-no-id-profile-verification.md`.
11. The local dedupe ledger path is `~/.hermes/state/continuity/x_post_dedupe.jsonl`. Verify the recorded entry in that file, not in `~/.hermes/state/x_post_dedupe.jsonl`. If a failed bird call leaves both `attempted` and `failed`, remember the `attempted` row may block that repo in later runs.

## Visual guidance

These posts work better with one image.
Preferred assets:
- a clean repo screenshot
- a product screenshot
- a generated editorial card if there is no strong native screenshot

If making a custom image card, reuse the proven light-mode editorial/card styles from `x-builder-connection-post-cards`.

## Definition of done

Done means:
- the repo facts are verified
- the post is short enough for X
- the post says more than a bare link drop
- the copy still feels native and not thread-like
- there is at least one usable visual direction
