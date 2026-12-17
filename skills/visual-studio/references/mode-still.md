# Mode 1 - Sparse AI still

Mode 1 is the default path for X and LinkedIn hero graphics, blog covers, explainer graphics, concept diagrams, Orca chat visuals, and `earshot` reply visuals. It runs on subscription Gemini `image-generator` or GPT image only (zero paid API keys) and costs about 25s and 15k tokens per image.

Escalate to Mode 2 (`references/mode-code.md`) if the visual requires motion, a real UI capture, or dense multi-row numbers that cannot tolerate AI raster drift.

## Canvas and density contract

- Background - Light warm paper (`#F7F5EF` or `#FAF8F4`).
- Ink - Dark charcoal (`#181818`).
- Accent - One accent color (`#C85A32` terracotta or `#1E5B70` slate teal).
- Hard bans - No dark mode, no purple on light paper, no rounded card grids, no badges, no status pills, and no emoji.
- Density cap - Stay strictly under 70 words across the whole image with at least 40% empty canvas.
- Callouts - Maximum 3 to 4 short callouts. Print each number once at the mark it explains. Never repeat the same header or metric across the title, callout, and footer.
- Text limits - Headline under 9 words stating the takeaway. Eyebrow formatted as `PROJECT / KIND`. No em dashes or en dashes in on-screen copy.

## Aspect ratios

- `16:9` - Wide link previews and horizontal X hero cards.
- `4:5` - Vertical X and LinkedIn feed posts.
- `1:1` - Square comparison plates and compact social cards.

## Style A - Editorial cutaway (default, 4-to-6-sentence recipe)

Modeled on the sparse editorial cutaway pattern (`04-gemini-direct.png` style, same pattern as `~/Desktop/Projects/media/visual-skills-bakeoff-2026-12-16/04-gemini-image-gen.png`). Never use 500-word slide templates. Build every prompt from 4 to 6 plain sentences.

1. Sentence 1 (Medium and canvas) - Name an editorial ink-and-watercolor architectural cutaway on warm `#F7F5EF` paper with crisp `#181818` linework, subtle `#C85A32` or `#1E5B70` accents, and 40%+ clean empty margin.
2. Sentence 2 (Title block) - Give the exact eyebrow (`PROJECT / KIND`), short headline under 9 words, and optional footer scope line in straight quotes.
3. Sentence 3 (Hero physical metaphor) - Describe one physical object or spatial contrast that proves the point visually. For example, show a cramped spiral brick staircase feeding a turnstile on the left vs a straight joined Y-pipe on the right.
4. Sentence 4 (Locked callouts) - State the 3 or 4 short label blocks verbatim in quotes, anchored directly to the structures they describe, with no duplicate numbers.
5. Sentence 5 (Negative guardrails) - Explicitly exclude dark backgrounds, purple hues, status pills, icon badges, rounded dashboard boxes, and invented text or version numbers.

### Example prompt (5 sentences, ~110 words)

```text
Create a square 1:1 editorial architectural ink-and-wash diagram on warm #F7F5EF paper with #181818 linework, muted terracotta and slate-blue accents, and over 40% empty canvas. At top center, set the small uppercase eyebrow "INVOICES / PERFORMANCE BENCHMARK" above the serif headline "One Join, 7.5x Faster". On the left, draw a tall brick spiral queue feeding a tiny turnstile labeled "BEFORE: 201 QUERIES · 1.8 s" and "1 list + 200 sequential lookups". On the right, show two pipes labeled "Invoices" and "Customers" merging into one clean conveyor labeled "SQL JOIN / EXISTING INDEX / 0 MIGRATIONS" and "AFTER: 1 JOINED QUERY · 240 ms", plus a small bottom note "200 Staging Invoices · 99.5% Fewer Queries" and "48 Tests Pass". Keep the layout sparse with crisp printed lettering, no badges or status pills, no purple tones, no dark surfaces, and no extra numbers or invented spec tags.
```

## Style B - Educator whiteboard (approved variant)

Modeled on `~/Desktop/Projects/media/visual-skills-bakeoff-2026-12-16/03-ericblue-visual-explainer.png` (`ericblue/visual-explainer-skill` whiteboard aesthetic compressed into a 4-to-6-sentence subscription prompt with zero paid API keys and zero 500-word bloat). Use for architecture flows, before/after engineering fixes, mental models, Mermaid-to-sketch diagrams, and shareable technical explainers.

- Surface - Bright off-white whiteboard `#FAFAFA` with subtle thin aluminum edge frame and generous clean margins.
- Marker colors - Strictly charcoal `#1F2937`, crimson `#C93B2B`, cobalt `#2563EB`, and forest green `#15803D` (zero purple/violet, zero dark mode, zero emojis, zero em/en dashes).
- Layout - Two or three crisp left-to-right zones joined by directional arrows, exact verbatim text labels, zero overlapping doodles.

### Example prompt (5 sentences, ~110 words)

```text
Create a crisp 3:2 hand-drawn educator whiteboard visual on a bright #FAFAFA surface with a thin brushed-aluminum border using charcoal #1F2937, crimson #C93B2B, cobalt #2563EB, and forest green #15803D dry-erase markers. Title it at top center "INVOICE LIST N+1 QUERY FIX" with subhead "200 Invoices Loaded in 1 Pass Instead of 201". On the left, draw a red dashed zone "BEFORE: 201 QUERIES" ("1.8 s") showing an "Invoices Table" feeding "App Loop" plus 200 sequential lookup loops to "Customers DB". In the center, draw a blue bridge arrow "THE FIX: SQL JOIN" noting "Uses Existing Customer Index" and "0 Migrations Needed". On the right, draw a solid green box "AFTER: 1 JOINED QUERY" ("240 ms · 7.5x Faster") showing "Invoices + Customers" flowing cleanly to a single table plus checkmarks "99.5% Fewer Queries" and "48 Tests Pass", with zero purple, zero emojis, and zero extra tags.
```

## AI generation defect checklist

Inspect every generated PNG closely before shipping. Reject or regenerate if any of these defects appear.

- Number rounding - Check decimal precision (`99.985%` turned into `99.98%` or `100%`) and unit swaps (`ms` vs `s`).
- Invented spec tags - Catch model filler such as `SYSTEM SPEC V1.2`, `FIG 04`, fake timestamps, or unrequested axis ticks.
- Repeated callouts - Confirm no figure appears twice across the headline, callout boxes, and footer.
- Identical diff panels - Verify left/right or before/after panels show distinct physical states instead of mirrored geometry.
- Garbled technical glyphs - Check monospace identifiers, CLI flags, and domain names character by character.

Run up to 2 prompt repair passes to fix named defects. If exact numbers or glyphs keep drifting, switch to Mode 2 (`references/mode-code.md`).

## Orca chats and `earshot` delivery

After the generated Mode 1 PNG passes the 5-point vision gate (`references/review-gate.md`):

- `earshot` replies - Pass `--visual-file <abs-path>` to `earshot run --format auto --visual-file <abs-path>`. Never pass `--visual` manually and never use retired `earshot` `src/explain-*.ts` HTML cards.
- Orca chats without `earshot` - Display the verified Mode 1 PNG via `orca-chat-visuals` `<img src="...">`. Never let `orca-chat-visuals` draw dense hand-coded SVG box walls.
