# House rules and conflicts

## Shared rules

Every visual produced in Mode 1 or Mode 2 follows these standing constraints.

- Light warm theme only (`#F7F5EF` or `#FAF8F4` paper, `#181818` ink, 1 accent such as `#C85A32` or `#1E5B70`). No dark mode, no dark glow, and no purple on light paper.
- Physical scene over box grids. Drawn objects carry real proportions rather than sitting as a symmetric grid of rounded cards.
- Density cap by format. Mode 1 editorial stills stay under 70 words with 40%+ empty canvas and max 3 to 4 short callouts; Mode 1 educator whiteboards stay concise and scannable across 2 to 3 zones; Mode 2 `epic-infographics` cutaway plates are approved for structured shareable infographics and posters.
- Clean typography. Mode 2 uses bundled `@fontsource` faces (`Fraunces`, `DM Sans`, `Newsreader`, `Source Sans 3`, `IBM Plex Mono`), with mono for exact figures. Never use Inter, Roboto, or Arial.
- Zero decorative clutter. No badges, no count chips, no status pills, no emoji, and no helper captions that restate the picture.
- Exact source fidelity. Numbers and strings come character for character from source text. Print each number once at the mark it describes. Illustrative charts must state `ILLUSTRATIVE DATA` in the eyebrow. Never invent axes, durations, averages, or spec tags.
- Real UI from source. Capture actual screens with Playwright rather than drawing fake app interfaces.
- On-screen text rules. Run `unslop` on every line first, allow zero em/en dashes in copy, keep headlines under 9 words, set eyebrow as `PROJECT / KIND`, and test legibility at 390 px width.

## Orca chats and `earshot`

- Generate a Mode 1 sparse still via `visual-studio` first and pass the 5-point vision gate (`references/review-gate.md`) before showing any reply visual.
- With `earshot`, pass `--visual-file <abs-path>` to `earshot run --format auto --visual-file <abs-path>`. Never use retired `earshot` `src/explain-*.ts` HTML cards.
- In Orca chats without `earshot`, display the verified Mode 1 PNG via `orca-chat-visuals` `<img src="...">`. Never let `orca-chat-visuals` draw dense hand-coded SVG box walls.

## Conflicts and resolutions

| Conflict | Source | Resolution |
| --- | --- | --- |
| Dark architecture diagrams | Hermes `architecture-diagram`, `post-video-director` | Use for structural layout only. Final output uses light warm paper. |
| 1920x1080 default | `hyperframes` default | Feed media is `1080x1350` (`4:5`). Wide `1920x1080` or `16:9` only for wide asks. |
| Inter on storyboards | `hyperframes/references/storyboard.md` | Working boards only. Shipped renders use bundled `@fontsource` faces. |
| Dark styles in backend tools | `epic-infographics` `dark-glass` and `blueprint` | Default to light or warm styles (`cutaway`, `editorial`, `naturalist-plate`, `retro-print`, `hand-drawn`, `park-poster`, `isometric-world`). Skip `dark-glass`, `blueprint`, and flat `swiss` unless Max asks. |
| Purple chart slots | `epic-infographics` `hand-drawn.md` `#9268B8` and `cutaway.md` `#7B5397` | Drop purple or violet slots on light paper. |
| Paid API key scripts | External prompt-template repos | Paid API keys are banned. Mode 1 uses subscription Gemini `image-generator` or GPT image only. |
| Remotion skills | Legacy `skills/remotion*` | Superseded by HyperFrames. Keep on disk only for migrating legacy Remotion code. |
| Overlapping direction notes | `post-video-director` vs `post-visual-direction` | Prefer `post-video-director` on Hermes lanes (newer, includes scorecard). |
| Illustrative wording | `explainer-visuals` vs post captions | Eyebrow states `ILLUSTRATIVE DATA`. Footer states scope or limit. |
| Dense SVG box walls | `orca-chat-visuals` | Generate a Mode 1 sparse still first, pass the 5-point vision gate, and render `<img src="...">` in the scratch HTML. |
| Retired reply explain cards | `earshot` `src/explain-*.ts` | Retired. Generate a Mode 1 still, pass the 5-point vision gate, and run `earshot run --format auto --visual-file <abs-path>`. |
