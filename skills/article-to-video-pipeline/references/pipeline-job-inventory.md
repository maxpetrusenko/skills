# Article → Video pipeline: job inventory (v1)

The ratable artifact. Every research lane answers one numbered job here; extend rows in place as lanes
land rather than writing a new file.

## Source thesis

One YouTube video ranks in AI Overview + Google + YouTube at once; video competition on commercial
`[tool] review / pricing / alternatives` queries is near zero, so a small channel can outrank a blog.
Suggested playbook: keyword first, one cheap horizontal take with a real human on camera, a re-filmed
vertical Short (do NOT clip the long video), auto-push the Short to TikTok, generate the review page FROM
the transcript and embed the video. Caveats the source states itself: these videos do not grow the channel
(the metric is business, not views), and obviously-AI faceless video destroys the trust the play runs on.

## Rating axes (1-5)

`$ per video` · `Max time per video` · `build effort` · `leverage` · `risk` — higher is better only for
leverage; higher is worse for the other four.

## Jobs

| # | Job | Notes |
|---|---|---|
| J01 | Topic + keyword engine | pick video topics from articles already published, plus YouTube/Google demand and a video-gap check |
| J02 | Script engine | article → hook, spoken script, b-roll cues, plus a separate Short script |
| J03 | Teleprompter lane | script → tight scrolling prompt beside the lens |
| J04 | Capture rig | camera/mic/light/screen capture, one-time setup |
| J05 | Presenter layer | face keyed and placed left/right beside the screen demo, branded background |
| J06 | Visuals + frames | b-roll, diagrams, motion graphics, AI image/video, reusable house-style library — the expensive one |
| J07 | Thumbnail generator | separate deliverable, own prompt + skill |
| J08 | Assembly automation | silence cut, captions, chapters, master render, zero manual editing |
| J09 | Shorts generator | vertical 60s variant with captions |
| J10 | Publishing / crosspost | YouTube API (long + Short), TikTok, scheduling, thumbnail + caption push |
| J11 | Metadata + SEO | title stacking, description, tags, chapters, end screen, pinned comment |
| J12 | Transcript → article write-back | update the live page from the transcript and embed the video |
| J13 | Ranking + AI Overview loop | verify citation, feed topic choice |
| J14 | Security vetting gate | verdict before any third-party skill/repo/plugin is adopted |
| J15 | Skill packaging | each job above becomes a reusable Hermes skill |
| J16 | Ops + storage | render host, queue, naming, archive, external volume |

## Nested sub-jobs (rate these when a lane hides more than one decision)

- J05: keying/matting · layout template · camera switching · avatar fallback
- J06: screen-demo capture · animated diagrams · AI image gen · AI video gen · stock library ·
  reusable motion-graphic template library · title/lower-third cards
- J07: face frame-pick from a take · cutout + relight · background/plate gen · text + badge composition ·
  CTR A/B test
- J10: YouTube OAuth + upload · Shorts · TikTok · scheduler · thumbnail push · captions upload ·
  analytics pull

## Research lanes

Wave 1 (highest uncertainty, dispatched together): J06 visuals and frames · J07 thumbnails ·
J05 face + recording + teleprompter · J10 publishing and crosspost.

Wave 2 (queued behind wave 1): J08 assembly + Shorts · J01 topic engine · J02 script engine ·
J14 the vetting framework itself.

Each lane writes `research/NN-<part>.md` and returns a compact summary pointing at that file.

## Open decision blocking J03/J05 fine-tuning

Does Max film himself for every video (real face, teleprompter script), or is the face layer one
pre-recorded base take reused with AI lip-sync for weeks he cannot film? Plan default: film real, lip-sync
as fallback only.
