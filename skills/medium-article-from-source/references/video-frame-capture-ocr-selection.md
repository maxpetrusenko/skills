# Video frame capture + OCR selection (real frames, no vision model)

Validated 2026-08-16 on the gaming-market-breaking run (Eo5w2S-h5dI). When the article
needs source frames ("capture frames with ffmpeg OR create SVG/HTML diagrams — prefer
real frames") and the worker has no vision tool, this recipe selects frames by their
on-screen content instead of guessing.

## Recipe

1. Download a low-res sample:
   `yt-dlp -f 'best[height<=480]/best' --no-playlist -o '/tmp/sample.%(ext)s' '<video url>'`
   (~100 MB for a 20-min video at 480p; a few minutes).
2. Get duration: `ffprobe -v error -show_entries format=duration -of csv=p=0 sample.mp4`.
3. Extract candidate frames every ~35-45s across the full length:
   `for t in 8 30 55 ...; do ffmpeg -y -v error -ss $t -i sample.mp4 -frames:v 1 -q:v 3 frame-$t.jpg; done`
4. Identify content WITHOUT viewing: OCR every candidate with the macOS Vision script
   (macos-screenshot-ocr skill, standalone inline swift version). Frames that carry
   on-screen graphics, headlines, charts, or product boxes OCR best, e.g.:
   - "100x / 83M" (scale graphic)
   - "70%" (memory-share graphic)
   - "101M CONSOLES SOLD" (Wii sales chart)
   - "GAME-KEY CARD • full game download via the internet is required" (Elden Ring box)
   - "Taking us OVER 5X the prices..." (quote card)
   Empty-OCR frames are usually b-roll shots without text — risky to use blind, skip them.
5. Pick 4-6 frames whose OCR text matches the article's sections; a caption on each:
   `![<what the frame shows>.](assets/youtube-frames/selected/NN-<topic>.jpg)`.
6. Hero image: fetch the YouTube thumbnail `https://i.ytimg.com/vi/<videoId>/maxresdefault.jpg`
   as `00-source-thumbnail.jpg` (matches the existing selected-frame convention).
7. The required V6 verifier checks the complete Markdown package; adding images does
   not exempt the article from that check.

## Current verification boundary

The selected frame and caption are asset evidence only. Run the required V6 verifier
against the complete Markdown and the independent semantic reviewer against all
reader-facing text. Do not use this frame recipe to impose a fixed frame count,
punctuation metric, quote count, or article format.

## Pitfalls

- **Frame text can conflict with article attribution.** The cost-warning graphic on screen
  read "ASHA SHARMA" while the article deliberately wrote "Microsoft said" (the person's
  title was unverified). Either skip that frame or caption it neutrally:
  "Microsoft's cost warning, as shown in the source video." Never let a caption assert a
  title/role the article deliberately avoids.
- **Caption wording**: describe what the frame shows; do not restate claims as fact.
  Keep the caption faithful to the selected asset and the framework's current Markdown
  format.
- The frames end up on the package at `assets/youtube-frames/selected/` and the export
  resolves the relative paths, so copy the whole selected/ dir with the article.
