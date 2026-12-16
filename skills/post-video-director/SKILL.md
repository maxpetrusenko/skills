---
name: post-video-director
description: "Use when an X or LinkedIn post needs media: finds the one idea, picks image, video, recording or no media, chooses a visual world that hasn't been used lately, writes the shot list and exact prompts, and sends the result through an independent reviewer. Output is a brief a generation job can run."
version: 0.2.0
author: built for Max, 2026-11-04
license: private
metadata:
  hermes:
    tags: [video, image, social, x, linkedin, direction, hyperframes]
    related_skills: [narrated-story-video, unslop, image-vision-verification, p5js, pixel-art, ascii-video, manim-video]
---

# Post video director

Max: "graphics should vary a lot per post." And from the hero image work, rated 2/10: crops and filters of one idea are not variety. A new idea in a new world is variety.

Output is one brief per post, from `brief-template.md`. Nothing here publishes.

## Scorecard: the gate before any render

Run this before step 3 and before calling `narrated-story-video`. Score the post text, not the picture you hope to make. Rendering is the expensive part, so a weak post stops here.

Derived from Max's outlier formula, `(3*bookmarks + 4*reposts + likes) / followers`, and the saved posts in his niche. Each dimension scores 0 to 5, with one line of evidence from the source.

| Key | Dim | What earns a 5 |
|---|---|---|
| `novelty` | Novelty / new finding | Tool or automation just completed; not a rehash |
| `stealable` | Stealable takeaway | Rule, prompt, checklist, or fix someone can paste tonight |
| `proof` | Proof | Number, before and after, or on-screen evidence readable muted |
| `hook` | Hook (0 to 1.2 s) | Contradiction or strangest true fact in frame 1 |
| `specificity` | Specificity | Named object, file or job from work_log, not vibes |
| `feedback_bait` | Usable how-to close | Closes on a concrete step the reader can do and when (no "steal this") |
| `save_shape` | Save/repost shape | List, one rule, or walkthrough others already bookmark |
| `craft` | Craft | First-second hook, muted story, no world drift or false depiction |

```
python3 scorecard.py check card.json    # exit 0 pass, 1 fail, 3 unreadable
```

**Ship if composite is at least 28 of 40 and there is no visual blocker.** The code decides. A missing dimension, a score with no evidence, or a blocker fails.

The **take-post lane** uses the same eight slots but swaps `feedback_bait` for `stance` (a clear opinion a reader can argue with); `scorecard.DIMS_TAKE` holds that set. Same 28-of-40 gate, same proof rule (earned from real experience).

- **Subject gate first:** only a finished finding or a finished tool or automation gets scored. Incomplete work stays silent, with no card written.
- **Text passes, video optional:** a passing post may still choose image or no media in step 3.
- **Score again after the render:** `craft` is a forecast until the frames exist. A blocker from `review_frames.py` becomes `visual_blocker` and fails the card.
- **Honest scores:** a dimension with no source evidence scores 0. Never invent proof to reach 28.
- **Length is soft:** aim for about 30 to 45 s or 90 to 110 words. Run longer if the turn needs it. Never cut a true beat to hit a number.

## Order of work

### 1. Read the post, then the source

Find the event behind the post in the thread or log. Posts compress, and a picture made from the compressed sentence often shows something false.

Example: the Delete Record post says "a dialog". The source says an Open File panel left over from an earlier step, and the "OK" came from the click tool. A picture of a "Delete this record?" box with a big OK would be false twice.

### 2. Name one idea and one sighting

Write both in one line each.

- **The one idea:** what the reader should believe afterwards.
- **The one thing a viewer should see:** a physical picture, seen in under a second, that carries the idea with no sound and no caption. If you can't name it, the post gets no media.

### 3. Choose the medium

Ask in this order and stop at the first yes.

1. Did it happen on a screen, and does existing footage show that moment? **Recording.** Real beats illustrated, and footage of something near the event doesn't count as showing it.
2. Is the idea a single reading, like a number, a transcript, or a before and after? **Image.** Nobody waits 20 seconds for what one look delivers.
3. Does it unfold: a wait, a surprise, a turn? **Video.** A story told in Max's voice goes to `narrated-story-video`.
4. None of these, or the idea needs a caption to be understood? **No media.**

Say why the other mediums lost.

**Take-post lane default.** A long-form "take" post (real moment, one-line thesis, ordered steps, owner and cadence; scored with `stance` in place of `feedback_bait`) defaults to **image or no media**. One clean ordered-steps card carries the whole shape in a single reading, so that is the usual answer. Choose **video only if the entry holds a real turn** (a wait then a surprise) that a card can't hold. Never render a turn the entry doesn't contain.

### 4. Choose the world

Run `visual_ledger.py next-allowed`, then pick from `catalog.json` by what the post is about, not by what looks good. The world should have an argument: linocut because nobody is in the room, proof marks because the post is about words.

Then `visual_ledger.py check`. Exit 2 means blocked: choose again, and don't argue with it.

The check blocks a world used in the last 10 posts, a 4th image, video or recording in a row, and the same subject in the last 10 posts. X and LinkedIn versions of one post are one row. No media breaks a streak and is never blocked.

Diverge before you commit. Write three different pictures for the idea. At least one should show no screen and no computer. Reject any picture that could sit on ten other posts.

### 5. Write the shots

Every shot gets a time, picture, camera move, transition, caption, sound, and exact prompt or code. One idea per shot. If a shot needs "and", it's two shots.

Video craft:

- **First second:** the strangest fact on screen, already moving. No logo, title card, or fade from black.
- **Muted:** the story reads with no sound. Captions are timed to real word times.
- **Phone:** caption at least 56 px on 1080 wide. Keep caption and subject in the central 1080x1350 so a 4:5 feed crop survives.
- **Pacing:** 2 to 5 s a shot. Nothing static for over 4 s. Hold longest on the turn.
- **No stock AI look:** no glow, no teal and orange, no faces looking into distance, no floating holograms. Pick a printmaking or physical medium, and no text from the image model.
- **Motion from HyperFrames.** Read `hyperframes catalog --json`; there are 448 items. Useful beyond fades: `cut-the-curve`, `match-cut`, `split-flap-board`, `oscilloscope-trace`, `ink-bleed-reveal`, `paper-collage-reveal`, `ordered-dither-pass`, `cursor-zoom-follow`, `filmed-screen`, `count-up`, `camera-shake`, `grain-overlay`, the `hw-*` family, and the caption set.

Formats:

| | X | LinkedIn |
|---|---|---|
| Video | 1080x1920, H.264, yuv420p, AAC, faststart | same file |
| Image | 1600x900, 16:9 | 1080x1350, 4:5 |

Render an image twice, composed for each shape, not cropped. Check platform limits at upload: these sizes are from experience, not re-read from the platforms' docs on 2026-11-04.

### 6. State how it fails

List named failures before rendering, in terms the reviewer can see: "OK shown as a FileMaker dialog", "a hand in frame", "caption below the 4:5 line".

### 7. Write Max's words, with no new ones

Text rules: short, fact first, nothing to sell, the method copyable. A finished tool states its one rule outright and closes on a usable how-to: the exact step and when to do it (Max 2026-11-10: never "steal this" or "break this"). Public names only: the Tantra Studio site is "Wellness" on screen, in captions, titles and filenames. Work that isn't finished gets neither, because it doesn't get a post. LinkedIn keeps the same words unless there's a reason. Say so either way. Run unslop. If the source contradicts the draft, flag it to Max and don't quietly rewrite him.

### 8. Generate, review, decide

```
python3 review_frames.py --media clip.mp4 --brief brief.md --round 1 --out review/ --spec 1080x1920
```

A separate `claude -p` subscription run with no API keys reads the frames. It runs with API keys stripped, and a result where `apiKeySource` isn't `none` is thrown away. The code decides:

- **ship:** nothing above minor, score at least 8.
- **rerender:** fix the named defects and run round 2.
- **no_media:** still weak after round 2. The post goes out with no media. Don't ship a weak clip because it took a long time.
- **error:** the reviewer didn't run. That's not a pass.

Copy any blocker into the card and re-run `scorecard.py check`. Then `visual_ledger.py record`. A no-media result is recorded too.

### 9. Present

The brief, 3 frames, the clip path, the reviewer's defects. Max approves in the drafts row. Nothing posts from here.

## Tools, checked on the mini 2026-11-04

| Tool | State | Real use |
|---|---|---|
| HyperFrames 0.9.12 | CLI, `add`, doctor OK. Needs temp on 4TB | All motion. 448 catalog items |
| ffmpeg, ffprobe | OK | Assembly, frames, loudness |
| Voice, `:8881` | OK, trained model on disk | See narrated-story-video. No style tags |
| Word times, `:8883` | Listening | Caption timing |
| whisper-cli, ggml-small | OK | The gate |
| `claude` at `~/.local/bin` | 2.1.312 | Reviewer. No full run proven yet |
| pixel-art scripts | `--help` OK, one render ran | Needs an input image, so draw sprites in PIL first |
| ascii-video | numpy and PIL present, SciPy unchecked | Self-written script per project |
| p5js | Setup OK. `export-frames.js` needs Puppeteer, unchecked | Load p5 in a HyperFrames page instead |
| architecture-diagram | HTML template | Dark SVG, layout reference for cyanotype |
| excalidraw | JSON only, no local renderer found | Not usable for pixels yet |
| baoyu-comic, -infographic, -article-illustrator | Depend on Hermes `image_generate`, which accepts prompts only. No image_gen entry found in config | Style and layout vocabulary, not generators |
| manim-video | **Not usable.** Manim and LaTeX not installed | Don't plan on it |
| cinematic-video-scrollytelling | Scroll pages and Veo clips | Not for post media |
| image-vision-verification | Its gate list is used by the reviewer | Fallback stack needs provider keys, skip |
| FLUX fp8 via ComfyUI | **Ruled out on the mini.** 17 GB checkpoint on 16 GB RAM took it offline | Worlds marked `needs_image_route` wait |
| Recordings | `~/Movies/demo-videos` on the Mac | `real-screen` world |
| Not available | Grok Bot generators, Cartesia (paid, Max's OK), NVIDIA | |

## Limits

One heavy process at a time on the mini. All work on `/Volumes/4TB`. Never symlink a skill into Desktop. Lane separation: no somatic or studio imagery in tech posts. Music follows the licence rule in `narrated-story-video`: licensed and credited, or none.

## Files

`scripts/visual_ledger.py`, `scripts/review_frames.py`, `scripts/scorecard.py`, their tests, `catalog.json`, `brief-template.md`. Hermes on the mini holds the live copy: `~/.hermes/skills/content-publishing/post-video-director/` and `~/.hermes/skills/media/narrated-story-video/`. Edit there, then run `sync_director.sh` to refresh the handoff package. Ledger: `~/.hermes/state/x_daily/visual_ledger.jsonl`.
