# The Higgsfield REST lane (Seedance 2.5 without the composer)

The web composer is not the only way in and usually not the best one. Higgsfield documents the same
Seedance 2.5 behind a REST API, and every setting the composer hides in a dropdown is a documented
parameter. No browser, no CLI install. (The vendor also ships an official Python client - `higgsfield-client` on
PyPI - which belongs in a project-local venv, never installed globally; read its source for the
terminal-status set, the poll interval and the per-call timeout instead of guessing them.)

## The call

```
POST https://api.higgsfield.ai/bytedance/seedance-2.5/{text-to-video|image-to-video|reference-to-video|video-edit|video-extend}
Authorization: Key $HF_API_KEY_ID:$HF_API_KEY_SECRET
```

- `resolution`: `480p` | `720p`.
- `duration`: integer 4-30. `-1` (automatic) is not supported.
- `aspect_ratio`: `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, `21:9`. 9:16 is official: read the panel, it only
  shows 16:9 in most screen captures, which is a fact about the panel, not the model.
- `generate_audio`: boolean. `output_format`: `mp4` | `mov`.
- `image_urls` (1-30), `video_urls` (1-10), `audio_urls` (1-10) on reference-to-video only. **Public URLs
  only**; `asset://` is rejected. text-to-video takes no media at all.
- Lifecycle: POST returns `{status: queued, request_id, status_url, cancel_url}`; poll `status_url` with
  backoff 2 s -> 10 s until `completed` / `failed` / `nsfw` / `canceled`, then download `video.url`.
- Docs: `docs.higgsfield.ai/docs/models/seedance-2-5/*`. `/docs/openapi.json` is NOT the catalog (it
  stops at Seedance v1) and the docs say so themselves. Model IDs live in `console.higgsfield.ai`.
- Price seen on `higgsfield.ai/api`: about `$0.144`/s promo, `$0.2057`/s list, so a 10 s roll is ~$1.44.
  Page reading, not a contract.

## Three gates that cost real money if you skip them

1. **Local reference files are not sendable.** Host them, then pass the URLs. If a project has local
   references but no hosted ones, a naive driver falls back to text-to-video and burns credits on a
   stranger's face: make the driver refuse that case rather than degrade silently.
2. **480p is not a free tier, it is a resolution — and a cost quote is not permission.** `generate cost`
   answers on a gated account while `generate create` refuses it, explicitly:
   `{"error_type":"job_minimum_basic_plan_required"}`. Quote it, check the account, then submit.
3. **Buy the capability test, not the plan, when the alternative door is gated.** Price the other door's
   single cheapest capability roll (Seedance 2.5 `mode t2v` needs no reference media at all: 5s 480p = 15
   credits) against the plan or subscription price and buy the test first — a plan bought to find out
   whether a capability exists at all pays twice, once for the plan and again when the test says no.

## Hosting the references on Cloudflare R2

`R2_ENDPOINT` is empty in the Doppler `api_keys` project, so build it:
`https://${ACC_ID_CLOUDFLARE}.r2.cloudflarestorage.com`. The bucket `social-agent` serves over the public
r2.dev base `R2_PUBLIC_BASE_URL`. Working upload:

```bash
doppler run -p api_keys -c dev -- bash -c '
  export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" AWS_DEFAULT_REGION=auto
  aws s3 cp face.png "s3://$R2_BUCKET/media/<path>/face.png" \
    --endpoint-url "https://${ACC_ID_CLOUDFLARE}.r2.cloudflarestorage.com" --content-type image/png
  curl -sI "$R2_PUBLIC_BASE_URL/media/<path>/face.png" | head -1   # verify HTTP 200 before rolling
'
```

Always verify the public URL returns 200 before submitting: a private bucket fails at request time with a
confusing error, not at upload time.

## Identity references: what actually works

Burned-in sheet crops are a trap. A 3-panel character sheet carries titles, labels and neighbouring
panels, and the model can reproduce the collage. Crop a single clean view out of the sheet first (ask a
vision pass for the bounding box in original pixel coordinates), keep the head-and-shoulders and the
full-body front as separate files, and prefer one real photograph head over any generated sheet.

## The composer lane next to this one

Same model, second lane, different binding rules. They are not interchangeable:

|  | API | web composer |
|---|---|---|
| references | positional (`image_urls[0]`) | NAMED elements: a character slot, a location slot, `@Name` |
| resolution | `480p` / `720p` | up to 1080p with bitrate tiers |
| prompt | one text field | text field plus element slots bound by the `@` token |

- **Name the element exactly the token the prompt uses.** `@Max` binds only if the character element is
  called `Max`. An element named "Max Petrusenko" binds nothing and the roll renders a generic man.
- **Settle identity versus wardrobe in the reference block.** When the plate and the `[CAST]` prose
  disagree (a headshot in a black tee against a prompt that dresses him for a dance studio), write the
  precedence explicitly: face, hair and age from the plate; wardrobe from the prose block. Otherwise
  the model averages the two.
- **Character element = one real, full-size, single-view photograph** - head and shoulders, plain
  background, no text, no neighbouring panels. A multi-panel character sheet is read as several people
  with its own backdrop attached, and a small crop that behaves fine inside `image_urls` (a 190x300
  face crop) resolves to mush as an element. Keep the sheet, the crop and the real photograph as
  separate, obviously-named files so the wrong one is not dragged in.
- **Location element = a real photograph of the set, or nothing at all.** Vision-verify the file's
  content before uploading: a convenience frame of a different room injects that room into every take.
  With no real plate of the set, leave the slot empty and let `[LOCATION]` prose carry it.
- **The prompt is lane-specific.** Emit a composer variant that replaces the positional
  `[REFERENCE MATERIALS]` block with named-element language; never hand-edit one prompt into the other,
  and keep both variants generated from the same roll file so a roll edit updates both.

## The CLI lane: 1080p, account auth, no API key (checked 2026-09-18)

`higgsfield-ai/cli` (MIT, binary named `hf`) is the third lane and the only one that reaches 1080p.
Install it **project-local, never globally** (no brew, no `npm i -g`): download the platform release
tarball, verify it against that release's `checksums.txt`, extract inside the project. A bare `hf` also
collides with the Hugging Face CLI on `$PATH`.

```
hf auth login                    # browser OAuth: no key, no .env entry at all
hf workspace list                # first run errors "No workspace selected" -> hf workspace set <id>
hf model get seedance_2_5        # live schema is the only trustworthy parameter list
hf generate cost <model> ...     # quote credits BEFORE spending
hf generate create <model> ... --wait --json
```

- `mode`: `t2v` (accepts no reference media at all) | `omni_reference` (needs >=1 reference; this is the
  identity path, `--image` repeated) | `video_edit` (exactly one video ref) | `video_extension`
  (`--extension-mode` required). `start_image` / `end_image` exist only in `omni_reference`.
- **Movement continuity is a reference CAPABILITY, and it picks the engine - not the price.** 2.5 takes
  `video_references` (up to 50 media files, 30 of them images) plus `start_image`/`end_image`, so a dance
  or contact phrase can arrive as real media; Seedance 2.0 Mini takes 9 images / 3 videos / 12 files; Wan
  3.0 takes image and video references but cannot combine `start_image` with reference media (`end_image`
  requires `start_image`); Veo 3.1 Lite takes `start_image`/`end_image` and NO reference media at all (and
  only 4/6/8 s), so it cannot hold a movement phrase however it is prompted. When two bodies in contact are
  in frame, buy the tier that takes the movement as media instead of the cheapest tier that renders skin.
- The live schema also carries `bitrate_mode standard|high`, `generate_audio`, `resolution 480p|720p|1080p`,
  and per-model reference caps: 2.5 takes 30 images / 50 files, 2.0 Mini 9 images / 12 files.
- Consent-page quirk: `auth login` writes a local `sign-in.html` that meta-refreshes to the OAuth
  authorize URL. When the consent page renders a plan upsell with the Allow/Deny buttons collapsed
  (`getBoundingClientRect()` returns 0x0, so a programmatic `.click()` silently does nothing), click
  **Skip & proceed to MCP** - that forwards to the authorize step and the loopback callback completes.
  Confirm in the CLI's own stdout (`Successfully authenticated.`), never from the browser.
- Credits gate everything, not auth: a fresh account gets 10 registration credits, and after the 2-credit
  `nano_banana_2` proof 8 remain while the cheapest Seedance 2.5 roll is 15 — so check
  `hf account status --json` before promising a roll, and never buy credits unprompted. Seedance 2.5 in
  credits is flat per tier and per second — 3/s at 480p, 7/s at 720p, 12/s at 1080p — which yields 15 (5s
  480p), 35 (5s 720p), 60 (5s 1080p), 70 (10s 720p 9:16) and 120 (10s 1080p high). Multiply the rate to
  scope a budget instead of re-quoting every roll. The cheap tiers are their own curve, not the 2.5 rate,
  so quote the tier you are actually buying: Seedance 2.0 Mini 480p/5s = 2.5 credits (720p/5s = 5,
  10s 480p = 5), Wan 3.0 480p/5s = 5 (10s = 10, 10s 720p = 17.5), Veo 3.1 Lite 4/6/8 s = 6/9/12,
  Kling 3.0 Turbo 720p/5s = 7.5, Grok Video 5s = 7.5, Wan 2.7 5s = 7.5, Gemini Omni 5s = 24,
  FLUX 3 Video 5s = 27.5. A remembered number from a different resolution or a different model is how a
  cheap test turns into an unplanned top-up. `hf generate cost <model>
  ...` quotes for free and is the price authority: the public pricing pages are client-rendered (the HTML
  returns nav text plus a title blob, no plan numbers), so quoting through the CLI beats scraping them.
  The smallest credit purchase is a $5 top-up.
- One wallet or two: `hf account status --json` returns `subscription_plan_type` alongside `credits`, and
  `hf workspace list` shows the workspace with PLAN and CREDITS on the same row (a free account reads one
  `Private` workspace, `free`, N credits, selected). Read those two commands to answer "what can this
  account spend" instead of assuming the API balance is separate from the composer's plan.
- Cheap end-to-end proof of a fresh lane: `nano_banana_2 --image <real photo>` costs 2 credits and
  exercises auth, auto-upload, job, and result URL in one call.
- Reference images do not lock likeness. A still generated from a real face plate came back photoreal but
  generic and waxy - same person type, not that person. The Soul path is the fidelity fix: `soul-id
  create` (paid plan required) then `--soul-id <ref>` on the soul models. Treat `--image` as framing and
  wardrobe control, not identity lock.
- Name trap: `higgsfield-ai/higgsfield` is a 2018 GPU-orchestration / distributed-training framework
  (`pip install higgsfield`), not the video company's engine. The SDKs are `higgsfield-client` (Python)
  and `higgsfield-js` (npm `@higgsfield/client`); the prompt/identity playbooks live in
  `higgsfield-ai/skills`.

## Handing over a paste-ready prompt (he is in the composer, not the terminal)

```bash
doppler run -p api_keys -c dev -- bash -c '
  export AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
  aws s3 cp review/prompt-<roll>-composer.txt "s3://$R2_BUCKET/media/<project>/prompts/<roll>.txt" \
    --endpoint-url "https://${ACC_ID_CLOUDFLARE}.r2.cloudflarestorage.com" \
    --region auto --content-type "text/plain; charset=utf-8"
'
# verify WHOLE-file delivery, not just HTTP 200
curl -s "$R2_PUBLIC_BASE_URL/media/<project>/prompts/<roll>.txt" | wc -c   # equals wc -c of the local file
curl -s "$R2_PUBLIC_BASE_URL/media/max-identity/innermotion/<plate>.png" | head -c 8 | xxd   # PNG magic
```

- Hand over the URL **and** the local path (`pbcopy < file`) in the same message; he may be reading it
  from the vendor tab or his phone, and a bare local path means typing the prompt out by hand.
- Verify by content: character count for text, magic bytes plus byte size for an image. A 200 says
  nothing about the body.
