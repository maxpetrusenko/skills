---
name: post-visual-direction
description: "Use when a post needs a visual that matches its claim."
version: 0.1.0
author: Hermes (for Max, 2026-10-30)
license: MIT
metadata:
  hermes:
    tags: [video, direction, visual, social, storyboard, ffmpeg, image-gen]
    related_skills: [duo-motion-direction, director-prompts, social-poster-ops, medium-article-generator]
---

# Post visual direction

## When to use

- A post, caption, or article is written and needs a card, still, or short vertical video.
- A draft visual came back and you cannot say what it has to do with the text.
- A visual was rejected as "not related" — that is a pass-1 failure, not a render failure.
- Any time the text contains a number that carries the claim: the number decides the shot.

Not for: dance or two-body footage (`duo-motion-direction`), or pure typographic cards where the words
ARE the visual.

## What it does

Turns a finished piece of text into a visual that is *about the text*. Three passes, in order, and no
rendering before pass 2 is written down:

1. **Comprehension** — what is this text actually about, who reads it, what must they see to believe it.
2. **Director's brief** — audience, cold-open hook, plot beats, pacing, cut grammar, b-roll list.
3. **Plate + type split** — generate literal plates, put the numbers and words on with real type.

Skipping pass 1 is the single most common failure: a post about model pricing rendered as arrows
hitting a bullseye, or tokens rendered as pills. The images were competent and had nothing to do with
the claim. Competence is not relevance.

## Pass 1 — comprehension (write this before anything else)

Answer in six lines, in this order. Do not skip the third.

```
SUBJECT:    the one thing the text is about, in five words (a model, a price, a policy, a person)
CLAIM:      the sentence that, if false, makes the post worthless
PROOF:      what a reader has to SEE to accept CLAIM (a number, a comparison, a before/after)
AUDIENCE:   who reads this, what they already know, what they are sick of hearing
REFERENTS:  the concrete nouns in the text — every one a candidate image
ENEMY:      the belief the text is arguing against (rank worship, hype, a competitor's framing)
```

Then build a **referent table**. Literal nouns from the text get first claim on each shot:

| shot | referent in the text | literal depiction | banned stand-in |
|---|---|---|---|
| 1 | the leaderboard / index | a board with two tied rows | a bullseye, a podium, a target |
| 2 | tokens per task | a counter decrementing over a task card | pills, coins, marbles |
| 3 | price per million tokens | a price sheet with two rows | a price tag with scissors |

**The banned stand-in column is mandatory.** Any image that could illustrate a *different* post is a
stand-in. Arrows, bullseyes, scales, chess pieces, lightbulbs, and hands-holding-things are all
stand-ins for everything and therefore about nothing.

Metaphor is allowed only when the metaphor is the subject's own vocabulary (for AI infra: racks,
GPUs, terminals, token counters, latency graphs, price sheets). Imported metaphors are how a technical
post ends up looking like a wellness ad.

## Pass 2 — the director's brief

One page, written like a director talking to a DP, not like a designer laying out a slide:

```
AUDIENCE:       who, and what they believe walking in
HOOK (0-1.2s):  the single frame that stops the scroll — must contain the PROOF, not a mood
PLOT:           3-5 beats, each one a change of state, not a restatement
SHOT LIST:      per beat — subject, framing, camera move, duration, what has to be legible
PACING:         cut lengths, where the edit accelerates, where it holds long enough to read
CUT GRAMMAR:    which joins — jump cut, match cut, insert, whip, hard cut on a number
B-ROLL:         the 1s connective shots that buy the cut time
TYPE-ON-SCREEN: the exact words and numbers, and who says them (only the numbers the post proves)
SOUND:          bed only / diegetic / narration — and why
END FRAME:      the line the viewer leaves with
```

Rules that make a brief usable:

- **The hook is the proof, not a vibe.** Open on the tied score, the price delta, the number that moved.
- **Every beat changes state.** "Shows the model" is not a beat. "The tie breaks into a price delta" is.
- **Pace for reading.** A caption needs ~1.6s for seven words at phone size. If a shot is 1.2s, it can
  carry a number but not a sentence.
- **Cut on the number.** Land the cut on the frame the figure appears; that is what makes an edit feel
  authored rather than assembled.
- **No shot without a referent.** If a shot cannot point at a noun in the text, it is decoration; cut it.

## Pass 2b — format: does this get a card, or a walkthrough?

A rendered illustration can state a claim; only the evidence can support it. If the text has a source
(a release page, a chart, a price table, a repo, a dashboard), the stronger format is a **walkthrough**:
real screen, slow deliberate moves, the author's voice on top.

| format | when | evidence on screen |
|---|---|---|
| motion card | the claim is arithmetic you can lay out yourself | numbers only |
| **walkthrough** | the claim lives on a page you can open | the actual chart, table, or terminal |
| talking head + b-roll | opinion, reaction, news framing | your face, cutaways |

Test: if a viewer asked "show me", could you open a URL and point at it? Then it is a walkthrough.

### Walkthrough grammar (measured, not vibes)

- **Change something every 2.5–4s.** A cut, a zoom, a cursor move, a caption appearing. Static screens
  narrated over are where retention dies.
- **The money shot holds 5–6s**, clean, no motion clutter. Contrast is what marks it as the point.
- **Narration under 150 wpm**, and never narrate what is visible. Narrate the *why* while the screen shows
  the *what*.
- **No intro.** Name the claim in the first 3s; credibility comes after interest exists.
- **Speed-ramp tedium** 3–8x with a caption that admits it.
- **Demo arc**: claim (0–3s) → evidence held (3–14s) → the figure that decides (14–28s) → reframe (28–38s).
- **Zoom ~2x, eased, and hold still** while the viewer reads; never zoom on page changes or per keystroke.
- **Freeze the frame** when the state only exists for half a second (a result, a confirmation, a price).
- **Captions burned in, two lines max**, broken at phrase boundaries, never over the control being shown.
- **Mute test** before shipping: if the argument does not survive without sound, most viewers lose it.

### Host rules

- **Face earns the open and the close.** Bubble (200–240px, above the caption band) or full-frame talking
  head for the hook, screen for the evidence, face again for the reframe.
- **Voice is the author's or it is not the author's video.** Captions-only is a fallback for muted autoplay,
  not a substitute; say so instead of pretending.
- **Never fabricate the face.** No generated presenter standing in for the user, no borrowed webcam clip.
  Either his footage, or no face.

### Building a walkthrough with no editor

1. Capture the real page: CDP `Emulation.setDeviceMetricsOverride` to a tall viewport, scroll to the section,
   `Page.captureScreenshot`. Screenshot the *sentence* and the *chart*, not the whole page.
2. Composite in HTML: plate as a layer, `--t` driven zoom/pan, caption card, bubble slot. Render frames with
   `social-poster/scripts/motion-card.mjs` (24 fps, 1080x1920, libx264).
3. Cut on the number: each shot ends on the frame the figure lands, not on a round duration.
4. Ship a timecoded script alongside so a real voice recording drops in without re-editing.

## Pass 3 — plate + type split

AI image models are good at scenes and bad at text. Split the work:

1. **Plates** — generate photographic or illustrated plates with *no lettering* in the style block, one
   fixed style block across all plates (light, palette, lens, grain). Ask for empty space where the type
   will land.
2. **Type** — overlay every number and word in real type (HTML → frames → ffmpeg, or ffmpeg drawtext).
   Numbers in the video must be numbers the post proves, nothing else.
3. **Assemble** — render frames with a deterministic renderer (see `social-poster/scripts/motion-card.mjs`
   for the HTML-timeline pattern: `--t` custom property, 24 fps, 1080×1920, libx264).

Style block that keeps a set coherent (rewrite the palette per project, keep the structure):

```
Style: cinematic still, <palette>, photoreal equipment, shallow depth of field, single practical light
source, fine grain, no lettering or numerals anywhere, vertical 9:16, subject in the upper two thirds,
clean negative space in the lower third for a caption card.
```

## QC — the blind read

Before publishing, take one frame from each shot and show it to a second model **without the text** and
ask: *what is this post about?* Pass conditions:

- the answer names the subject class (an AI model, a price, a benchmark), not the visual device
  ("arrows", "pills", "a target") — a device answer means the image is about itself
- every number on screen appears in the post
- no caption covers the subject; the caption card clears the platform's bottom UI band
- the last frame alone states the takeaway

A single "arrows/pills/target" answer rejects the shot even if it is beautiful. This is the check that
was missing when a pricing post shipped with a bullseye.

## How this plugs into Max's lanes

- **Posts (social-poster)** — the thesis stage produces the claim and the numbers; this skill turns the
  post text into the visual. Text and visual must be generated from the same sentence.
- **Articles** — `medium-article-generator` supplies the piece; run pass 1 on the thesis, not the intro.
- **Contact-improv / dance footage** — hand off to `duo-motion-direction` once a beat needs two bodies on
  screen; that skill owns the engine doors and the two-body wall.
- **Renderers on disk** — `social-poster/scripts/motion-card.mjs` (HTML timeline → mp4),
  `youtube-video-pipeline` for longer cuts.

## Pitfalls

- **Competent but irrelevant.** A clean, well-typed, beautifully grained frame can still be about nothing.
  Relevance is decided in pass 1, not fixed in pass 3.
- **Metaphor drift.** Ask "could this frame illustrate an unrelated post?" If yes, it is a stand-in.
- **Trusting generated text.** Image models garble numerals. Never let the model draw the number that
  carries the claim.
- **Tight safe areas.** Bottom caption cards must clear ~250px of a 1920-tall frame on X, more on Reels.
- **Widows in captions.** Break lines deliberately (`<br/>`), never let the last word sit alone.
- **Over-tight rhythm.** Three shots in nine seconds with three sentences reads as a slideshow. Fewer,
  longer, or fewer words per shot.
