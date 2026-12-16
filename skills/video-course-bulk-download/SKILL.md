---
name: video-course-bulk-download
description: Use when downloading a PandaVideo course to MP4, and when re-branding those videos (cut the platform intro + prepend a brand card).
---

# Video Course Bulk Download

Bulk-download an entire online course whose videos are embedded in a Bubble-built course app (players: plyr-wrapped YouTube + PandaVideo iframes). Goal: a verified MP4 per lesson, organized by module, no stubs.

## Workflow

1. **Get the rendered HTML, not the shell.** `curl`/probe on the course URL returns only the Bubble SPA bootstrap (~39KB, no video iframes). Videos exist only in the rendered DOM, and content may be login/render-gated. Obtain the DOM via a real browser, or the user pastes it. Video IDs live in the player iframes.

2. **Identify the players** in the rendered HTML:
   - YouTube (module intros): `plyr__video-embed` wraps an `<iframe src="https://www.youtube.com/embed/<YT_ID>?...">`; poster at `https://i.ytimg.com/vi/<YT_ID>/maxresdefault.jpg`. Download with yt-dlp on the embed or watch URL.
   - PandaVideo (lessons): `<iframe src="https://player-vz-<acct>.tv.pandavideo.com.br/embed/?v=<uuid>">`.

3. **Extract every PandaVideo ID**: `\?v=([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})`. A module page repeats each video inside several hidden group containers with the SAME id — dedupe; the copies are one video, not extra content.

4. **Resolve the real stream URL** for each ID (see references/pandavideo-hosts.md): `https://b-vz-<acct>.tv.pandavideo.com.br/<id>/playlist.m3u8`. The `embed` and `vod-` hosts serve 6-second stub clips; only the `b-vz-` host serves the full HLS.

5. **Download to MP4**: `yt-dlp --no-warnings --merge-output-format mp4 -f 'bv*+ba/b' -o <ABS_OUTPUT_PATH> <m3u8 url>`. Build `-o` paths in Python subprocess, not a bash function (see pitfalls).

6. **Verify each file is real**: `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 <file>` must be > 30s and size > 2MB. The stub is ~6s / ~94KB.

7. **Dedupe across module pages.** Course UIs render a cross-module/course-wide lesson list on every module page, so the same IDs recur. Keep a running set of seen IDs and download only genuinely-new ones. Late modules often contribute only their intro; the rest of the "lessons" are duplicates already captured.

8. **Fan out bulk downloads to parallel subagents**; hand each child the FULL explicit ID, output path, and stream URL. After they report, re-run the ffprobe sweep yourself — never trust self-reports for external writes.

9. **Rename modules/videos to their titles** (Max wants the file tree self-describing, not numeric-only). Module folders → `modules/<N> - <Module Title>/`; each video → `<Lesson N - Title>.mp4` (keep the `Lesson N` prefix so they sort in order). Map old→new explicitly and verify every rename landed (a silent miss leaves a stray file).

10. **Re-brand: cut each video's platform intro and prepend a brand card** (Max's spec: a branded intro + module name + lesson title replacing the App-Sell/PandaVideo logo card). Full recipe in `references/intro-replacement.md`, but the essentials: detect the intro CUT POINT by LUMA jump (not motion), and rebuild via a FILTER-complex concat + re-encode (never stream-copy — the GOP is ~6s and the concat demuxer corrupts duration on mixed timebases).

11. **Store heavy media on the mini 4TB, not a near-full local disk.** This Mac has ~14G of course video; at 97% disk a local `_edited` copy does not fit. Write edited output locally only if free space allows, then `rsync` to the 4TB (`/Volumes/4TB/<Course>/`), keeping originals either local or on the same 4TB. Free space first by clearing caches (npm cache, `~/.cache`) — that also means `/usr/bin/df` showing a mounted 4TB is not enough: prove it with a real write (`touch` + `dd` 8MB + `mkdir`) before starting, because a wedged external volume still answers `df`/`stat` while every write and directory read fails.
12. **Destination discipline.** Never stage a library this size on a production host (a VPS also serving live apps) or on a boot disk under ~15GB free. A quick `curl` test proves rate limiting is absent, but "it fits and nothing crashed" is not the same as "it is safe to park 200GB there". If the big volume is unreachable, fix the volume (see `macos-storage-and-volume-ops`) instead of quietly picking a smaller host — the user notices and the data has to be moved again.
13. **Run the batch as a resumable, self-reporting job, not an interactive loop.** The rules that each cost a re-run:
    - Resolve the stream URL and download in the SAME pass. Signed HLS tokens expire in hours, so a queued URL is a dead URL.
    - Write `dest.part`, then `os.replace` to `dest`; count a row done in the ledger only when status == ok. Recording failures as done makes them silently never retry.
    - Pick the rendition explicitly from the master playlist by RESOLUTION and archive the highest. Derive smaller formats from that master later — one download per video, never one per format.
    - Budget 2 requests per video (page + master playlist) when judging rate limits. Abort on HTTP 401/403 (session died) instead of grinding the whole list; sleep 20-40s and continue on 429/503. Defaults that held on a ~1000-video library: batch 40, 5 workers, 1-2.5s jitter between fetches, 30s cooldown between batches.
    - Emit metadata as you go: `<module>/<program>/<NN>-<title>.mp4` per file, a per-folder `metadata.json`, a global `_index.jsonl` and a `_state.jsonl` resume ledger. Resolve the folder from the row's resolved module field, not from a raw category list (the two diverge and scatter one program across two trees).
    - Size the job before quoting GB or hours, and measure rather than estimate: a 1080p HLS rendition ran ~19.4 MB/min (~1.2 GB/hour), 270p ~2.4 MB/min, giving ~250 MB per video and ~250 GB for a 1000-video library — higher than a per-minute estimate suggests, because a handful of long classes reach 1.3-1.8 GB each. The top rendition is normally 1080p; there is no 4K to chase, so archive it and derive smaller formats later. Budget 2 HTTP requests per video and expect ~16-27 MB/s at batch 40 / 5 workers, so that 250 GB is a few hours.
    - Stopping or probing the writer from inside an `ssh host '...'` command needs a bracketed pattern (`pkill -f "[d]l2.py"`). A plain `pkill -f dl2.py` also matches the remote shell's own command line, so it kills your ssh session — empty output, exit 0, and a job that is still running.

## Pitfalls

- **`ffmpeg` will not mux into a `.part` file.** `-f mp4` must be passed explicitly; without it ffmpeg exits with `Unable to choose an output format` before fetching a byte, so every video in the batch reports failed with no visible cause in the log.
- **A manifest keyed on a single id field silently loses rows.** Videos that expose no chapter/lesson id come through blank and get skipped without an error (11 of 1020 vanished that way). Build a stable `key` per row — the id when present, the slug otherwise — and key the filename and the resume ledger on it.
- **The `<video src>` in a rendered page is usually a `blob:` MSE URL and is useless.** Take the m3u8 from the `<source>` child, or better, from the platform's own frame endpoint (`.../program_content?cid=<id>&playlist_position=sidebar&preview=false` style), which returns it server-side with the session cookie and needs no browser.
- **A delegated download task with a missing/incomplete video ID reports success with nothing downloaded.** Children are context-isolated: they know nothing from your conversation, and no filename/id in the task reads as a silent no-op that still returns `status=completed, failures=[]`. Always put the exact ID, output path, and full stream URL in BOTH the goal and the context.
- **Bash shell functions drop their first arg in this environment** — building `-o <path>` inside a bash function silently loses the path and can write junk/zero files. Use Python `subprocess.run([...])` passing the absolute path as argv; verified to work.
- **Never trust the `vod-`/`embed` host.** A ~6s output is the wrong-host stub. Switch to the `b-vz-` subdomain. Verify with ffprobe duration, not file size alone.
- **Trust nothing from a background subagent for file presence.** After the batch, run one consolidated `scripts/verify_mp4s.sh` sweep over every `.mp4` and flag any < 30s, unreadable, or missing against the expected lesson list.
- **Detect the intro cut point by LUMA, not by inter-frame motion.** The platform intro card is a near-black static frame (mean luma < 30) and content is bright (luma ≥ ~50, often 100+). A motion threshold misfires on the card's fade-in animation (its own diff can spike to ~10-13 at 1-2s), cutting too early and leaving the logo in. Rule: content starts at the first 1fps frame where luma ≥ 35 AND (luma - previous) ≥ 15. Videos that start bright (talking-head intros, some lessons) and long static PlayList reels have no boundary → cut = 0 (still prepend the card, no trim).
- **Intro replacement requires a full re-encode, not stream-copy.** Sources have a ~6s GOP, so a fast-seek `-ss <n> -c copy` lands on a keyframe and barely trims; and the concat demuxer with `-c copy` inflates/corrupts duration when the two segments have different timebases (video 1/90000 vs intro 1/60000). Correct approach: filter_complex `[0:a]...concat=n=2:v=1:a=1`, re-encode `libx264 -preset veryfast -crf 20` + aac, and normalize the intro to the SOURCE's params (width/height/fps/SAR/audio rate — probe each file, do not assume 1928x1080/60)
- **Brand-card subtitles get clipped if the text stack sits too low.** Render the card at full resolution and keep the bottom title line ≥ ~5-8% safe-area margin; pull the whole logo+wordmark group up and tighten spacing, then vision-check the card before mass-producing it for ~50 videos.

## Support files
- `references/pandavideo-hosts.md` — which host subdomain serves the real stream vs the stub.
- `references/intro-replacement.md` — full intro-cut + brand-card recipe (luma detection, PIL card, filter-complex concat re-encode, parallel/disk notes).
- `scripts/verify_mp4s.sh` — consolidated ffprobe sweep (duration + size + stub/error flagging).
