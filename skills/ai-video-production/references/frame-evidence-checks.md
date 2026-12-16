# Frame evidence: what to measure instead of eyeballing

Every claim made about footage - a generated scene, a reference video, a seam between two scenes - has a
cheap measurement behind it. Run the measurement; a vision model's read is a second opinion, never the
evidence.

## On-screen text carries meaning: pair the words with the frames

When captions, title cards or overlays carry the argument, pictures alone do not give the meaning. OCR
every sampled frame and pair each span of text with the frame that showed it.

```bash
tesseract "$FRAME" stdout --psm 6 -l eng tsv      # TSV = per-word confidence, not just text
```

1. Sample at a fixed interval, scaled to a fixed width (`-vf scale=960:-1`), timestamps written with
   underscores.
2. Keep words with `conf >= 60` and require at least a word or two. On grass, skin, fabric and foliage
   tesseract returns long confident-looking strings that are pure invention - this floor is what removes
   them.
3. Collapse consecutive samples with identical text into one span with one representative frame.
4. Write `pairs.json` (`t`, `frame`, `text`, `conf`), `spans.json` and a `timeline.md` listing each span
   beside its frame path, then read the representative frames with the vision tool to check the OCR.

Tesseract traps, both of which present as "image file not found" and look like a corrupt frame:

- A filename with several dots (`f_0000_00.00s.jpg`) is mis-parsed as `failed to open locally with tail
  <name>` - Leptonica reads the tail after the last dot as the format. Use underscores for timestamps.
- An absolute path can be refused by the child process while your own process reads the same file fine.
  Fix: `subprocess.run([...], cwd=str(frame.parent))` with a bare `frame.name`.
- Capture stderr as bytes and decode with `errors='replace'`, or one bad byte kills a `text=True` parse.

## Label frame timestamps, or every citation in the write-up is quietly wrong

An extractor that names frame `i` at `i * interval` is shifted one interval late, because the first frame
ffmpeg writes is at t=0. Fix the label to `(i - 1) * interval` and keep the convention in one place:

```bash
ffmpeg -i in.mp4 -vf fps=1/3 -q:v 3 frames/f_%04d.jpg   # frames/f_0001.jpg is t=0.00s, NOT 3.00s
```

This matters most downstream, where a doc cites a timestamp for a caption, a cue or a behaviour change:
a systematic one-interval shift makes every citation in the write-up wrong while looking exact, and the
reviewer's only defence is to re-extract and count. So when a claim carries a time, extract that one frame
and read it before repeating the number, and when reusing another session's `frames_text.json`, check the
naming convention before trusting any quoted timestamp.

## "Are these the same shot?" is a number, not an opinion

A vision read agrees with the phrasing of the question, and the same frame pair gets called a match cut
in one read and a jump in the next. Diff them:

```python
from PIL import Image, ImageChops, ImageStat
s = ImageStat.Stat(ImageChops.difference(a, b))
print('mean', s.mean, 'rms', s.rms)
```

~1-2 of 255 mean per channel is codec noise across a join (that IS the match); tens of 255 is a different
shot. Always diff a control pair 2-3s apart inside the same shot, and quote both numbers, so the small
one is interpretable and someone else can re-check the claim.

## Before any framing, aspect or composition claim: find the real picture

Supplied and returned footage is routinely padded. Scan row mean luma across a probe frame for the active
band, then crop to it before compositing, OCR'ing or describing it:

```python
rows = [sum(im.crop((0, y, w, y + 1)).getdata()) / w for y in range(h)]
top = next(y for y, v in enumerate(rows) if v > 24)
bot = next(h - 1 - y for y, v in enumerate(reversed(rows)) if v > 24)
print('active band', top, bot, bot - top + 1, 'of', h)
```

A "vertical" phone clip can be a padded landscape image - measure before quoting a framing claim, and
crop before the bars inherit into a composite or a regenerated scene.

## Contact sheets a reviewer can actually read

- Light background, uniform tile size, each tile labelled with its timestamp BELOW the picture.
- ~5 tiles per row for subject/limb judgement; fewer, larger tiles when text must be read.
- Keep the sheet background clearly distinct from black bars in the footage: on a black sheet the gutters
  get reported back as "black bars in the video" and the real defect is buried.
- Read the sheet, then read the specific frames it flags at full size before acting on either.
