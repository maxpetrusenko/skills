---
name: x-builder-connection-post-cards
description: Create short builder/founder X connection posts with attached light-mode image cards, using live X pattern research and Desktop-first asset saving.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [x, twitter, social-media, content, image-cards, founders, builders]
---

# x builder connection post cards

Use this when:
- the user wants recurring X posts like “builders let’s connect”
- the post should include an attached image/card
- the user wants the image asset saved to Desktop before posting
- the goal is simple founder/builder connection bait without sounding fake or overdesigned

## Outcome

Produce:
1. one short X post draft
2. one matching image card asset saved to `~/Desktop`
3. one text file on `~/Desktop` containing caption + asset path + alt text + backups

## Core principles

What works:
- very short copy
- one audience
- one question
- low text density on the image
- light mode
- editorial/founder-note feel
- simple card or screenshot energy

What to avoid:
- Canva disease
- dark mode unless explicitly asked
- marketing-poster energy
- too many ideas on one image
- fake “networking guru” tone
- vague mush like “would love to connect with amazing builders in AI”

## Proven fallback research path

If normal web research is blocked or Firecrawl credits are exhausted:
1. use `bird whoami --plain` to confirm X access
2. use `bird search ... --json --plain` to pull live examples
3. inspect examples that include `media`
4. if needed, run `vision_analyze` on media URLs to extract composition patterns

Useful search patterns:
- `bird search '"builders let\'s connect"' -n 5 --json --plain`
- `bird search 'founders let\'s connect' -n 5 --json --plain`
- `bird search '(build in public) (image OR visual OR screenshot)' -n 5 --json --plain`

## Pattern extraction rules

From live examples, prefer images that are:
- clean and sparse
- one headline, maybe one small subline
- not overloaded with metrics or feature grids
- visually credible as founder/build-in-public content

Use sentence shapes, not copied phrasing.

## Recommended post shape

Best default:

`builders let’s connect.`
`what are you shipping right now?`

Good backups:
- `builders let’s connect. what’s the most interesting thing you’ve built lately?`
- `builders let’s connect. what problem are you obsessed with right now?`
- `builders let’s connect. what ugly manual process are you trying to kill?`

## Repo-post variant learned live

When posting about trending repos, do not collapse the copy into a one-word label like `tool` or `framework`.
The stronger shape for this user is:
- line 1: repo name + what changed / what it is
- line 2+: 3–5 concrete bullets or fragments
- every bullet should explain why the feature matters for agents, AI workflows, builders, or operators
- prefer concrete verbs and user outcomes over generic hype
- keep it scannable, but allow more detail than Tom Dörr’s one-line style

Good shape:

`🛠️ repo-name vX.Y.Z — plain-English hook:`

`🎯 feature one + why it helps agents`
`📦 feature two + workflow payoff`
`🧭 feature three + reliability or UX benefit`
`🧱 feature four + debugging / visibility benefit`
`📤 feature five + data / integration benefit`

Rules:
- 4–6 bullets is the sweet spot
- each bullet should be 4–10 words, not a single noun
- mention agent/AI payoff directly when true
- use repo-native nouns from the changelog/readme, then translate them into user value
- avoid vague filler like `great for builders` unless tied to a concrete capability
- avoid forced thread energy; one dense post is usually enough

Example style:

`🛠️ playwright-cli v0.1.9 — sharper tools for coding agents:`

`🎯 highlight + show --annotate for visual confirmation`
`📦 drop files & clipboard data into flows`
`🧭 generate-locator for more stable refs`
`🧱 snapshot --boxes for bounding-box debugging`
`📤 --raw and --json everywhere for agent pipelines`

## Image creation workflow

Preferred implementation on this machine:
- generate PNG locally with Python + PIL
- save directly to `~/Desktop`
- use light background, subtle grid/texture, one soft accent blob, rounded card
- use a real font from macOS system fonts
- keep the image to one headline + one subline

If the user asks for multiple visual directions, a good split is:
- option 1: cleaner “research/presearch-style” editorial card
- option 2: more premium “cover image” editorial composition

Important runtime finding:
- Hermes `image_generate` may be unusable if `FAL_KEY` is missing
- local skill-based generators may also be blocked if `GEMINI_API_KEY` / `GOOGLE_API_KEY` are missing
- when that happens, do not stop at prompt-writing; synthesize the styles locally with PIL and label them clearly as fallback variants

Recommended layout:
- size: `1600x900`
- background: warm light neutral
- central rounded card
- small tasteful pill label at top-left
- large serif headline
- smaller sans-serif reply prompt
- minimal decorative accent only

Good font mix on macOS:
- headline: `/System/Library/Fonts/NewYork.ttf`
- body: `/System/Library/Fonts/Supplemental/Arial.ttf`
- mono/meta if needed: `/System/Library/Fonts/SFNSMono.ttf`

## Important design correction learned live

Do not include obvious internal/mockup/meta text such as:
- `v1`
- process commentary
- “why this works” notes
- agent/version labels

A first pass with meta commentary looked too much like a design mockup.
The better version removed nearly all meta elements and felt more native to X.

## Verification

After generating the PNG:
1. check dimensions with `sips -g pixelWidth -g pixelHeight <file>`
2. run `vision_analyze` on the local PNG
3. confirm:
   - clean
   - light-mode
   - low-text-density
   - not too busy
   - not too meta
4. if the vision check says it looks like a mockup or presentation slide, simplify and regenerate

## Deliverable file pattern

Save:
- image: `~/Desktop/builders-connect-card-vN.png`
- text draft: `~/Desktop/builders-connect-post-vN.txt`

The text file should include:
- final caption
- image path
- alt text
- 2–3 backup captions

## Machine-specific findings

- Firecrawl/web search may be unavailable due to credits; bird live search is a solid fallback for X content pattern research
- `bird search` uses `-n`, not `--limit`
- on this machine, `bird whoami --plain` confirms the active account quickly before doing content research
- user taste here prefers Desktop-first asset saving before any post action
- if image APIs are unavailable, use local Pillow composition as the production fallback instead of blocking on credentials
- practical fallback outputs that worked well:
  - `~/Desktop/builders-connect-option1-presearch.png`
  - `~/Desktop/builders-connect-option2-cover.png`

## Definition of done

Done means:
- there is a usable short post draft
- there is a usable attached-image asset on Desktop
- the image has been visually checked and simplified if needed
- the result feels like founder content, not social-media slop
