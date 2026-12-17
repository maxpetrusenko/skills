# Director pass

Write 4 lines before generating any still, diagram, GIF, or video.

## The 4 lines

1. Intent - One sentence stating what the viewer takes away, or `NO_IMAGE` when a visual adds nothing.
2. Hero object - One physical visual metaphor that carries the claim, never a box grid or rounded card grid.
3. Locked facts - Exact verbatim strings, numbers, and units copied from the source text. Anything omitted here stays off the canvas.
4. Mode pick - Mode 1 (sparse AI still) by default, or Mode 2 (local code render) when motion, a real UI capture, or exact math demands it.

## Template (`DIRECTOR.md`)

```text
SOURCE:      paste exact source text or metrics here
INTENT:      one sentence takeaway (or NO_IMAGE)
HERO OBJECT: one physical metaphor that proves the point
LOCKED FACTS: verbatim numbers, units, and labels only (never rounded or invented)
NOT SHOWN:   metrics or axes absent from SOURCE
MODE PICK:   Mode 1 | Mode 2 (state trigger if Mode 2)
```

For Mode 2 clips over 3 seconds, append one beat line per segment (`TIME`, `ON SCREEN`, `HERO MOVE`).

## Motion rules (Mode 2 clips and films)

- Keep social clips to 3 to 5 seconds with one hero move per beat and a 1-second hold on the finished key frame.
- Map animations linearly to timeline time (`window.__timelines` paused GSAP timeline in HyperFrames). Never call `Date.now`, random generators, or network requests.
- Motion belongs only on digit reveals, proportional bar fills, or axis cursor sweeps. Color swaps or static boxes do not earn motion.
- Films over 15 seconds follow the HyperFrames `story.md`, `spec.md`, and `storyboard.md` flow with the 4 director lines as page 1 of `SPEC.md`.
- AI-generated video on Hermes lanes adds `director-prompts` (locked look block, 1 camera move per shot, exact shot durations) and `duo-motion-direction` for two-body shots.
- X video campaigns on Hermes lanes follow `post-video-director` (scorecard 28 of 40 and visual ledger).
