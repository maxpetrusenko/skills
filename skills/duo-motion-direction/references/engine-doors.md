# Engine doors — endpoint shapes and verified prices

Read 2026-09-17/18. Every price line says how it was obtained. **first-party** = read off the vendor's
own page/spec; **first-party, transcribed** = vendor-published but read via a tracker's copy;
**reported** = third-party only. Anything else is UNVERIFIED and says so. No key was present on this
machine when this file was written (`python3 scripts/seedance.py doctor` → all four missing).

## Seedance 2.5 doors

| door | model id | submit | poll | auth | 480p $/s | 720p $/s | 1080p $/s | provenance | notes |
|---|---|---|---|---|---|---|---|---|---|
| **Replicate** | `bytedance/seedance-2.5` | `POST https://api.replicate.com/v1/models/bytedance/seedance-2.5/predictions` body `{"input": {...}}` | `GET urls.get` until `status: succeeded`, `output` = mp4 url | `Authorization: Bearer $REPLICATE_API_TOKEN` | $0.1028 | $0.2312 | — | reported (seed-video.com 2026-08-23) matching BytePlus base; script header treats it as the working rate | no minimum top-up; inputs `image` (first frame, data-URL ok), `last_frame`, `reference_images[]`, `seed`, `generate_audio`; no video input priced |
| **fal** | `bytedance/seedance-2.5/text-to-video`, `/image-to-video`, `/reference-to-video` | `POST https://queue.fal.run/<model>` | `GET status_url` → `response_url` → `{"video": {"url"}}` | `Authorization: Key $FAL_KEY` | $0.2205 | $0.4730 | $1.164 | **first-party** (fal model page: $0.0214/1K tokens, "roughly $0.4730 per second" at 720p) | image and audio refs free; video refs bill input + output; `image_url` + `end_image_url` for i2v |
| **BytePlus ModelArk** | `dreamina-seedance-2-5-260628` | `POST https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks` body `{model, content:[{type:text},{type:image_url, role:first_frame|last_frame}], ratio, duration, resolution, generate_audio, return_last_frame}` | `GET .../tasks/{id}` → `status: succeeded`, `content.video_url` (+ `last_frame_url`) | `Authorization: Bearer $ARK_API_KEY` | ~$0.103 | ~$0.231 | ~$0.569 | first-party, transcribed (BytePlus 5-s worked examples: $0.514 / $1.156 / $2.843) | token billing `(input + out_dur×w×h×fps)/1024`, charged on success only; **availability excludes US/Canada/UK/AU/NZ** (Indonesia listed); free 2M video tokens attach to Seedance 1.0 pro, not 2.5; `camera_fixed` flag exists |
| **Higgsfield API** | `bytedance/seedance/v1/{pro/fast\|lite}/{text\|image}-to-video` | `POST https://api.higgsfield.ai/<path>`; `POST /estimate/<same path>` → `{"credits","usd"}` | `GET status_url` | `Authorization: Key $HIGGSFIELD_API_KEY_ID:$HIGGSFIELD_API_KEY_SECRET` | via `/estimate` | via `/estimate` | — | **first-party spec**: `docs.higgsfield.ai/docs/openapi.json`, 50 paths, **no Seedance 2.x path** | Seedance 2.5 on Higgsfield is web/MCP only. The "$0.144/s Seedance 2.5 API" figure in `research/21a` and `research/17` is not an API rate. Outputs retained **7 days** (first-party billing-and-retention doc). Credits expire 1 year (API doc) vs per cycle (plans doc) — unresolved |
| Atlas Cloud | Seedance 2.5 | submit + poll | — | — | flat | **$0.134 flat** | — | reported (plan doc, `.hermes/plans/2026-09-18_*`), not re-read here | **$25 minimum top-up** — loses on a $1 test |
| WaveSpeedAI | Seedance 2.5 | per run | — | — | — | ~$0.36 std / ~$0.20 turbo | — | reported (seed-video.com) | per-run $0.81–$1.30 |
| Runway Dev | `seedance2_5` | — | — | — | 20 cr/s ($0.20) | 30 cr/s ($0.30) | 68 cr/s ($0.68) | first-party (docs.dev.runwayml.com pricing; credits $0.01) | 80-credit minimum per 2.5 job |

**Seedance 2.5 capabilities (first-party, seed.bytedance.com + BytePlus product page):** 4–30 s per
generation, 24 fps, 480p/720p/1080p (no 4K), aspect 21:9/16:9/4:3/1:1/3:4/9:16/auto, text-, image-,
reference-, video-edit and video-extend modes, up to 30 images / 10 video / 10 audio references,
native audio co-generated, dialogue in double quotes is lip-synced. Vendor's own listed weak points:
minor shape distortion, implausible motion in unusual cases, lip-sync drift with several speakers.

## Veo 3.1 (Gemini API) — the only engine that has produced clips here

Endpoint: `POST https://generativelanguage.googleapis.com/v1beta/models/<model>:predictLongRunning`,
poll the returned operation. Key: any Gemini API key (the past spend used env `KEY`). All clips came
back 1080x1920, 24 fps, 8.00 s, H.264 + AAC 48 kHz with native audio.

| model | 720p $/s | 1080p $/s | 4K $/s | provenance | notes |
|---|---|---|---|---|---|
| `veo-3.1-generate-preview` (Standard) | $0.40 | $0.40 | $0.60 | **first-party** ai.google.dev pricing, "last updated 2026-09-16" | no anatomical gain over Fast on disk |
| `veo-3.1-fast-generate-preview` | $0.10 | $0.12 | $0.30 | first-party, same page | accepts `parameters.negativePrompt` |
| `veo-3.1-lite-generate-preview` | $0.05 | $0.08 | — | first-party, same page | **rejects `negativePrompt`** with 400 INVALID_ARGUMENT |

Operational: 8 s hard cap per generation; `429 RESOURCE_EXHAUSTED` on the 6th–7th of 7 concurrent
submits and again on 3 image-to-video attempts within ~6 min of a 7-clip burst — budget for retries
and submit ≤5 at a time. Image endpoint (`gemini-3-pro-image`, $0.134/plate) stayed up while Veo
was 429ing.

## Engines with no working door here

| engine | state | evidence |
|---|---|---|
| MiniMax Hailuo-02 / 2.3 / H3 | key valid, video refused | `status_code 2056` "Token Plan usage limit reached" on `/v1/video_generation`; `400` "TokenPlan or Credit does not currently support MiniMax-H3 series models" on `/v2` |
| Hedra router (veo/kling/seedance/sora/minimax…) | no `HEDRA_API_KEY` in Doppler `api_keys/dev` | `research/19` §1 |
| Kling 3.0 / Wan 3.0 / MiniMax H3 via Higgsfield web menu | web product only ($0.042 / $0.0476 / $0.0715 per s console list) | not an API rate we can hit; first-party console read |
| Local (Wan 2.2, LTX-2, SCAIL) | dead on Apple Silicon | no M-series local video-gen success in any captured thread (`research/21b` §3.7); this box is a 16 GB M2 Pro |

## Retention and download rules

- Higgsfield: **7-day output retention** (first-party). Replicate/fal/BytePlus: not verified — assume
  URLs expire; `scripts/seedance.py run` downloads to `output/seedance/<project>/<scene>.mp4` as soon
  as status is terminal, and writes `cost_usd_est` per scene into `manifest.json`.
- Every call is appended to `output/logs/seedance_calls.jsonl` (no key material).
- Failed / NSFW-rejected requests are not charged on Higgsfield (first-party FAQ); BytePlus charges on
  success only. Replicate/fal failure billing UNVERIFIED.

## Spend ladder (agreed before any key is handed over)

1. Replicate, Seedance 2.5, 480p, 10 s, one two-body contact scene from the taxonomy — **$1.03**.
2. Same, 720p — **$2.31** — only if 480p moved but is too soft to judge skin.
3. Second engine (fal 480p $2.21, or a Higgsfield web run) — only if 1 and 2 disagree.

Stop at the first rung that answers "does Seedance 2.5 keep two touching bodies separate across five
frames". A yes reopens the duo plan; a no means the contact beat is filmed for real.
