# Image audit results — 4-package playlist (2026-08-16)

Audit of article images in 4 packages under
`/Users/maxsmacmini/Desktop/Projects/social-poster/data/article-workspace/articles/`
against Max's Image Selection Rules. Vision verdicts from `/usr/local/bin/claude -p`
on the mini (temp-dir method: copy target frames to `/tmp/inspect_*` as A.jpg/B.jpg/...,
cd there, prompt references filenames — claude ignores passed image args).

**STATUS: audit + re-extraction + vision scans COMPLETE. Swaps NOT yet written**
(worker hit the 50-call iteration cap mid-task, matching the known
"Batch-delegation tail pattern" — the ORCHESTRATOR must finish: copy picks into
`assets/youtube-frames/selected/`, write new article versions, export, commit+push,
CF Pages deploy, curl-verify 200, update version.json/workflow.json).

## Environment facts (verified this run)

- mini ffmpeg = `/opt/homebrew/bin/ffmpeg` **9.0.1** — `-vsync` REMOVED, use `-fps_mode vfr`.
- Source video resolutions: sam-altman 256x144 (low ceiling!), phone-dreams 640x360, think-clearly 1280x720. lorem-ipsum has **NO video file** (transcript + frames.md only) — re-extraction impossible, use existing frames.
- Re-extraction outputs still on the mini: `/tmp/ex_altman` (208 frames), `/tmp/ex_phone` (360), `/tmp/ex_think` (381). Scan tables: `/tmp/altman_scan1-5.txt`, `/tmp/phone_scan1-3.txt`, `/tmp/think_scan1-2.txt` (scan index == filename: sc_001.jpg is frame 1).
- claude vision batching that worked: ~40-60 frames/call, filter-prompt ("output ONLY frames that are sharp AND show no person AND contain diagram/text; output nothing for talking heads") to keep output tight on large pools.

---

## 1. youtube-sam-altman-worry-openai-_eytkvzqbnq (article-v8)

Section map: hero(firing headline) / nonprofit kill-switch / government-in-exile(war room) / memo-dossier / employee letter / who-decides.

| Used image | Verdict | Why |
|---|---|---|
| 01-fired-newsroom.jpg | ✅ KEEP | sharp, no face, Forbes "This Is Insane" headline, fit 10 |
| 02-nonprofit-kill-switch.jpg | ✅ KEEP | sharp, hands only, "2. NON-PROFIT CONTROL" board, fit 8 |
| 03-government-in-exile.jpg | ❌ REPLACE | presenter FACE visible at war-room board |
| 04-dossier.jpg | ❌ REPLACE | person gesturing, face partly visible |
| 05-employee-letter.jpg | ❌ REPLACE | presenter FACE holding letter |
| 06-who-decides.jpg | ✅ KEEP | sharp, no face, gold figure vs board figures, fit 8 |

**Replacement picks (from /tmp/ex_altman scans, all sharp + no faces):**
- 03 war-room section → board-crowd scenes `sc_022/sc_023/sc_026` (blue crowd vs silver board, 9/10) or `sc_016/sc_038` (hands placing pieces, 8/10).
- 04 dossier/memo section → `sc_034/sc_039/sc_40` (gold figure vs blue crowd standoff, 9/10) or `sc_013/15` (figurine board, 8/10). No pure document overlay exists without a face.
- 05 employee-letter section → headline cards `sc_006/sc_007/sc_008` (NYT/Guardian "exodus" 9/10), `sc_010` (Forbes 8/10), or title card `sc_008` batch5 "KING OF THE CANNIBALS" (10/10) / `sc_025` "AFTERMATH" (10/10).
- Candidates dir frames 02-openai-board.jpg was never vision-scanned (call omitted it) — verify before use; 03/06/09/10 candidates are all face-heavy (3-4/10).

## 2. youtube-phone-dreams-hrzc6na62bo (article-v14)

Section map: hero(phone in public) / attention-economy chart / notification interrupt / phone-as-prop.

| Used image | Verdict | Why |
|---|---|---|
| 01-phone-in-public.jpg | ❌ REPLACE | sharp but IDENTIFIABLE FACE (generic pedestrian — fails max-1-person rule; not the author showing something) |
| 02-attention-economy-chart.jpg | ❌ REPLACE | sharp, no face, but GARBLED AI chart labels (HOCOG/ALFARET/BORGARAM) + play-button overlay = credibility risk |
| 03-notification-script-interruption.jpg | ✅ KEEP | sharp, no face, "A NOTIFICATION ON YOUR PHONE" phone graphic, fit 8 |
| 04-phone-as-prop.jpg | ❌ REPLACE | FACE (Chase Hughes/NCI lower-third talking head), fit 5-6 |

**Replacement picks (from /tmp/ex_phone scans):**
- 01 hero → `sc_013` (notification screen text, 9), `sc_028` (lockscreen 09:00 notification, 9), `sc_052` (text conversation, 9), `sc_030` (night city traffic, 8).
- 02 chart → `sc_020` (tech bar chart, 9), `sc_051` (data dashboard bar charts, 9), `sc_016` ("YOUR ATTENTION" text graphic, 7).
- 04 phone-as-prop → `sc_031` (hands holding iPhone+laptop, 8), `sc_023` (hand holding phone closeup, 8), `sc_017` (hands holding smartphone dark, 8), `sc_011` (phone dock/laptop, 8).
- Selected/ files are md5-copies of candidates/ (frame-10=01, frame-50=02, frame-175=03, frame-900=04).

**CORRECTION (2026-08-16, think-clearly v13): the `sc_039` "Systems Thinking 101 tree diagram" pick was WRONG.** The file copied as `00-systems-tree.jpg` (md5-identical to `/tmp/ex_think/sc_039.jpg`) is a PRESENTER TALKING-HEAD, not a diagram — confirmed by two independent mini claude vision checks AND local OCR (zero text; a real diagram would OCR "SYSTEMS THINKING" etc.). The scan-index→content mapping in this audit's think-clearly section was itself unreliable. v13 replaced the hero with a web-sourced Wikimedia Commons CC0 Cynefin diagram (see SKILL.md "Web-sourced hero image" section, think-clearly v13 extensions). RULE: treat any audit pick-list as a hypothesis — OCR-verify every frame claimed to be a diagram before shipping (`scripts/ocr_check.swift`), and expect talking-head interview videos to have NO usable non-person diagram frame at all.

## 3. youtube-think-clearly-genius-mjtgkm-h__m (article-v11)

Section map: hero / clear system / chaotic system / Apple-iphone binary.

| Used image | Verdict | Why |
|---|---|---|
| 00-source-thumbnail.jpg | ❌ REPLACE | presenter FACE + "THINK IN SYSTEMS" poster (thumbnail) |
| 02-clear-system.jpg | ❌ REPLACE | presenter FACE seated, "1. CLEAR" label |
| 05-chaotic-system.jpg | ❌ REPLACE | presenter FACE, "4. CHAOTIC" label |
| 04-iphone-simple-system.jpg | ❌ REPLACE | generic talking head, NO label, fit 2/10 for Apple section — filename promises iPhone but frame has none |

**Replacement picks (from /tmp/ex_think scans — this video is a talking-head interview; NO pure Cynefin quadrant diagram exists in frames 1-126 scanned):**
- 04 Apple section → candidates dir `13.jpg` (Steve Jobs keynote slide w/ iPod/Phone/Internet icons+labels, 6/10 — has Jobs' face but slide is the point; last resort) — or re-scan frames 127-381 for the Jobs segment (scene scan covered the whole video, segment exists per transcripts).
- Clear-system section (M&M's/Van Halen anecdote) → `sc_058` (Van Halen VH logo, 7/10) or `sc_060` batch2 (candy bowl product shot, 7/10).
- Chaotic section → no face-free CHAOTIC card; best available slide frames `sc_033` (systems confusion slide, 9) / `sc_060` batch1 (reasons-we-confuse-systems slide, 9) fit the "why smart people get it wrong" section instead.
- Hero → `sc_039` ("Systems Thinking 101" tree diagram, 9/10) or `sc_016` (reasons-we-get-confused slide, 8).
- NOTE: labeled category cards (1. CLEAR / 4. CHAOTIC) are 10/10 fit but ALL contain the presenter — cannot use them under max-1-person rule unless this article's single person frame is one of them.

## 4. youtube-lorem-ipsum-mystery-kl1pdqzqhm4 (article-v11)

Section map: hero(desk artifact) / 1966 Letraset sheet + provenance.

| Used image | Verdict | Why |
|---|---|---|
| 00-source-thumbnail.jpg | ✅ KEEP | sharp, no face, LOREM IPSUM Letraset desk scene w/ Latin book, fit 9 |
| 02-library-interview.jpg | ❌ REPLACE | BLURRY + two faces (library interview), fit 3 |

**Replacement pick:** `selected/01-mcclintock-correction.jpg` — sharp, no face, document/source text naming McClintock + de Finibus (fit 8), matches the provenance/sourcing section. No video to re-extract from; 03-letraset-hunt and 04-email-answer are blurry+faces (3/10, 1/10) — unusable.

---

## Remaining steps for the orchestrator (per package)

1. Copy chosen picks into `assets/youtube-frames/selected/` (semantic names matching old slots, e.g. `03-board-warroom.jpg`).
2. New article versions: altman v9, phone v15, think v12, lorem v12 — update image refs + alt text to describe the NEW frame content (old alt text describes the replaced person frames).
3. `cd /Users/maxsmacmini/Desktop/Projects/social-poster && export PATH=/usr/local/bin:$PATH && npm run articles:export-public-preview -- --package data/article-workspace/articles/<slug> --article article-v<N>.md --site-root /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com/nextjs --allow-low-rating`
4. Commit + push `public/medium/<slug>/` from the mini repo; if rejected, `git pull --rebase origin main` then push again. Do NOT touch other slugs' dirs.
5. Deploy: `gh workflow run 'Cloudflare Pages Fallback Deploy' -R appDevelopment-tech/maxpetrusenko.com --ref main` from the main Mac; `gh run watch <id> --exit-status`; fonts.gstatic.com flakes → retry once.
6. Verify: `curl -s -o /dev/null -w '%{http_code}' https://www.maxpetrusenko.com/medium/<slug>/` == 200 AND page contains new image filenames.
7. Update version.json + workflow.json (version, articleFile, status=preview_deployed_waiting_max_schedule_approval, note the image audit).
