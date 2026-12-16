# QA fan-out pattern + Max's issue-list output format (2026-08-21)

Two related conventions that emerged this session: (1) the multi-lane QA recipe for
auditing a batch of pending Medium articles, and (2) the exact output format Max
asks for when reviewing article batches.

## Max's preferred output format (verbatim)

For any article-batch report (pending inventory, QA issues, scheduled list), Max
asks for the numbers in the order they appear in the field. Two variants observed:

### Variant A — pending table (1) name 2) link 3) tags 4) status
```
1) Something Is Jamming GPS Over Europe. The Clue Was in Space
https://www.maxpetrusenko.com/medium/youtube-gps-jamming-clue-space-tz23g-uxcga/
GPS Jamming | Geopolitics | Space — ready to schedule (preview deployed)
```
- Numbered (1), (2), etc., not bullets.
- Group by readiness (ready → nearly ready → blocked) when the list is long.
- Tags are proposed when missing from local state (most packages don't store them).
- Status field is the bottleneck — never claim "ready" unless the preview is 200
  AND version.json says `preview_deployed_waiting_max_schedule_approval` (or that
  it has been retitled to a new title already scheduled on Medium).

### Variant B — per-article issue list (1) article name 2) bullet issue list
```
## 1) Something Is Jamming GPS Over Europe. The Clue Was in Space
- [HERO:BLOCKER] Wrong asset — satellite map shows overlay text "WHO PAYS FOR WATER"
- [HERO:BLOCKER] Severe title/visual mismatch
- [HERO:MAJOR] Live page stacks text on an image that already has text
- [PROSE:MAJOR] 1,901 total / 1,832 body — over 1,800 cap
...
```
- `##` heading per article with the number in the title.
- Bullets (not sub-numbers) for the issue list.
- Each bullet tagged with `[CATEGORY:SEVERITY]` — categories: HERO, PROSE, STRUCT,
  FACTS, FUNNEL, MEDIA, VISUAL, STRUCTURE. Severities: BLOCKER, MAJOR, MINOR, HIGH,
  MEDIUM, LOW, PASS, INFO, + (positive).
- Be exhaustive — Max has explicitly said "want to see you see them all". Smaller
  findings are still worth recording; do not silently filter to blockers only.
- End with a cross-cutting pattern summary (blockers across N articles, banned
  patterns appearing X times, etc.) so Max can see the meta-failures at a glance.

## The QA lane fan-out (committee-of-Lunas)

When Max asks for a per-article audit (any of the 23 pending previews this session
triggered it), the wrong move is to run them serially — each article takes 90s+ for
vision + prose + structure checks. The right move is **8 parallel subagent lanes**
with these exact properties:

- **Model**: `gpt-5.6-luna` (the configured `delegation.model` and `auxiliary.vision.model`).
  Luna is vision-capable, so a single lane does both vision-analyze and prose check.
- **Batch size**: 3 articles per lane (5 lanes + 1 with 2 covers 23). Larger batches
  hit the per-subagent tool-call budget and start timing out at ~3min.
- **Per-article checklist** (must be in the lane prompt verbatim):
  - HERO: download img from preview HTML, vision-analyze for (a) readable text,
    (b) overlay-on-text stacking, (c) faces, (d) reveal-spoiler wording, (e) generic
    stock feel, (f) semantic fit, (g) watermark/deformities, (h) click-worthiness 1-10.
  - PROSE: copy the source markdown, run anti-slop script
    (`~/.hermes/skills/content-publishing/anti-slop-prose-check/scripts/anti_slop_check.py`)
    for em dashes, not-X-but-Y, glue pivots, Direct answer blocks, colon reveals,
    stacked short sentences, word count vs 1600-1800, stock language.
  - STRUCTURE/FUNNEL: TLDR blockquote (and NOT labelled "Direct answer"), read-next
    + About-author footer, title/subtitle/hero funnel, overlay duplication, real list
    formatting, inline source links, body images (YouTube frames vs generic stock,
    no presenter-only frames, no timestamp captions).
  - FACTS: spot-check 3-5 specific numeric/technical claims against the source.
- **Output schema**: enforce `output_schema` with `findings: [{article, issues: [str]}]`
  (the validator catches malformed lanes).
- **Report-only**: explicit "Do not fix anything; only report." in the prompt.

## Subagent result parsing gotchas (proved this session)

The displayed async-completion summary is **head + tail truncated** — typically
1,500 head + 500 tail, with the full output saved to
`/Users/maxpetrusenko/.hermes/cache/delegation/subagent-summary-N-<ts>.txt`.
When an 8-lane batch reports, the display may show only 1-2 articles per lane even
though all 3 succeeded. **Always parse the saved JSON file directly**:

```python
# Robust parser: each lane file may contain multiple JSON objects concatenated
# OR a single JSON with articles in an array. Use balance-based splitting.
import re
raw = open(f).read()
parts = re.split(r'\{"article":"', raw)[1:]   # split on each article object
for p in parts:
    title = p.split('"', 1)[0]
    m = re.search(r'"issues":\[(.*?)\]\s*\}', p, re.S)
    issues = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1)) if m else []
```

A naive `json.loads(open(f).read())` will fail on these files because the agent
sometimes embeds them in plain text or splits arrays across objects.

## Vision provider limitations (Luna-specific)

**Unsupported `temperature` parameter** — Luna rejects requests with
`temperature` outside its supported range (some agent contexts pass `temperature=0.7`).
Symptom: vision-analyze returns an error or empty response. The subagent should retry
without the explicit temperature, or document the failure as "vision unavailable" in
the issue list (still useful — the human can re-verify those articles manually).

Observed 2026-08-21 failures (4 of 23 articles):
- Modern Life Feels Fake Because the Interface Replaced the World
- A Thirty-Minute Psychedelic Is Perfect for an Impatient Market
- Your Immune System Is Not a Shield. It Is a Controlled Civil War
- The Boundary Between Life and Matter Is Breaking

## Cross-cutting defect patterns (this session's audit surfaced)

The 23-article sweep revealed four recurring defects that any future audit should
flag at the class level rather than per article:

1. **Wrong hero asset deployed** — the hero image URL points at an image from a
   different article (e.g. GPS article shows "WHO PAYS FOR WATER" overlay; Screen
   Age article shows a "New England add-on house"). Caused by preview-deploy race
   or by accidental cross-pollination in the export step. Fix: regenerate the
   preview from the correct assets; verify the live HTML <img src> before
   declaring fixed.

2. **Live URL 404 hero + alt text duplicates title** — several articles have
   `hero-overlay.jpg` returning 404 while the asset path still references it
   (laundry, negative-time, oligarchy, boundary-life-matter). The alt text
   often duplicates the title ("Time Runs Both Ways", "Power Leaves A Paper Trail"),
   which would fail the no-overlay-duplication rule if the asset ever renders.
   Fix: re-upload the asset or repoint the HTML to the working version.

3. **Banned "Direct answer" labels** — 7 articles still carry `**Direct answer:**`
   header. The medium-structure-gate from 2026-08-19 bans this; the audit must
   check the LIVE HTML, not just the source markdown, because the export may add
   a blockquote wrapper that masks the label.

4. **Live title mismatch** — the preview shows a different title than the
   request/published one (e.g. Immune System shows "A Dirty Cut Explains Your
   Body's War Budget", Phone Dreams shows "Your Phone Gets Hours a Day and Still
   Barely Shows Up in Dreams"). Caused by the package being republished under a
   new title in version.json but the export still pointing at the old title.
   Fix: re-export with the current `version.json.title` and verify the live <h1>.

## Refinement: where this audit fits in the pipeline

The QA fan-out is the **last review gate before schedule pick**. It should run:
- After every preview deploy (per package or per batch).
- Before Max opens the "schedule" picker, so the issue list is fresh.
- NOT before the structure gate (medium-structure-gate.py) — that runs in the
  export step and is the worker's responsibility. The QA fan-out is editorial
  review, not the export blocker.

Recommendation at the end of a QA fan-out: name the 5-6 articles that pass cleanly
("ready to schedule as-is") so Max can pick immediately without re-reading the full
report. This was the 2026-08-21 close — six articles flagged clean.
