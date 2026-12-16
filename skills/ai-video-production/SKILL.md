---
name: ai-video-production
description: Use when generating video with AI models, not a camera.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [video, generation, ai, presenter, realism, providers]
    related_skills: [video-understanding, article-to-video-pipeline, youtube-thumbnail-generation]
---

# AI Video Production

Generating footage with models instead of a camera: a presenter who talks, b-roll that carries a beat,
vertical shorts, product shots. This skill is the decision layer (which provider, in what order, what
proves it worked). Frame-level verification of the RESULT lives in `video-understanding`.

## When to Use

- The user wants video produced without filming, or wants an AI presenter / avatar / talking head.
- Choosing between generation providers, or pricing a route before spending anything.
- A generation came back wrong and you need to know whether to re-prompt, spend more, or change tool.
- Judging whether AI footage is good enough to publish under the user's own brand.

## Rules

1. **Pick the provider by the constraint that BINDS, then verify that constraint from the live schema.**
   The binding constraint is almost never price or resolution - it is the one that destroys the asset:
   maximum length in a single generation (stitching two generations creates an identity seam no post
   step removes), whether the tool needs filmed footage at all, whether it emits alpha, whether it can
   take an arbitrary still as the identity source, and whether it accepts a VIDEO reference at all -
   movement continuity has to arrive as media, so a lane with no video-reference input cannot hold a
   dance or contact phrase however it is prompted, and its cheaper per-second rate is not a comparison.
   Read the machine-readable spec, not the marketing
   page: pricing pages are usually client-rendered and return no text, while the API schema is exact.

   ```bash
   curl -s https://api.<vendor>.com/v3/openapi.json -o /tmp/spec.json   # then grep fields, not prose
   python3 -c "import json;d=json.load(open('/tmp/spec.json'));print(json.dumps(d['components']['schemas'],indent=1)[:2000])"
   ```
   Grep the schema for `duration`, `resolution`, `aspect_ratio` and the enum values. This is how you
   find a ten-minute single-generation ceiling that no product page mentions, and it also reveals what
   the vendor resells (a router's schema lists every third-party model it proxies). That schema is also
   the honest list of which MODEL VERSIONS are callable: a console or web menu routinely advertises a
   newer version with its own price tag attached while the public API still only serves the older one.
   Confirm the version appears in the spec before quoting its rate or planning a test around it - else
   the price is real and the route is not. Probe script: `scripts/provider_model_probe.py`.

   The public spec is not the same list as **what this account's key can call**. Before promising an
   asset, enumerate the models scoped to the credential in one unauthenticated-free call and read it as
   the real menu:

   ```bash
   curl -s -H "x-goog-api-key: $KEY" \
     "https://generativelanguage.googleapis.com/v1beta/models?pageSize=300" \
     | python3 -c "import json,sys;print([m['name'] for m in json.load(sys.stdin)['models'] if 'veo' in m['name']])"
   ```

   If a documented model id answers 404 while the endpoint is healthy, the id moved or the tier lost
   access - enumerate, do not retry the same id, and do not blame the prompt. A model absent from the
   account's own list is an entitlement/tier question (billing, plan, region) with the fix outside the
   codebase: report that plainly and offer the neighbouring lanes with prices rather than spending the
   session on driver debugging. Enumerate for EVERY key on the host before saying a lane is closed - the
   shell env and the dotenv file often hold different credentials with different entitlements.

2. **Author the AUDIO first, lock it, then generate video against that locked file.** The voice,
   the breaths, the fillers and the pauses are the performance; the picture is fitted to them. Never
   generate the video from one cut of audio and then edit the audio - any tempo, level or trim change
   after lip-sync silently desyncs it, and it desyncs subtly enough to look "almost right". Write
   disfluencies into the script BEFORE synthesis if you want them spoken: a model cannot perform a
   hesitation that is not in its input.

3. **One long take beats many short ones whenever identity matters.** Stitched segments drift - the
   face, the wardrobe and the lighting move between joins, and the join is where a viewer's trust goes.
   If the subject is a person, buy the provider whose single-generation limit covers your full runtime,
   even at a higher per-second price; spend the difference on the voice instead of on more segments. When the piece genuinely needs several
   setups (widths, angles, venues), do not concatenate independent generations - CHAIN them: extract
   the last frame of shot N and pass it as the first-frame image of shot N+1, so the join is a cut
   inside one continuous world rather than a costume change. Mechanics, transports and shot-design
   rules: `references/scene-handoff-chaining.md`.

4. **Realism is produced in post, and only a few of the tells are load-bearing.** Room tone under the
   whole track so there is no mathematical silence between phrases, picture-only jump cuts that leave
   the audio untouched, uneven pacing from synthesising in uneven chunks, and audible breaths. Grain,
   vignette, glare and camera drift are cosmetic and cannot rescue a bad performance - do them last,
   and never present them as the reason something looks real. Depth checklist and the ranked tell list:
   `references/realism-and-imperfection.md`.

5. **Two bodies in sustained physical contact is the hardest case in the whole category - test the
   exact subject before committing budget.** Weight transfer between two interacting people is what
   these models fake worst: hands fuse, limbs pass through torsos, and the pose sequence jumps between
   impossible states. Verify with ONE cheap clip on the subject itself before a volume run - and make that clip the
 SINGLE-SUBJECT version of the shot. The contact wall is a two-bodies-in-frame property, so a solo take
 buys identity fidelity, room match and delivery-tier skin WITHOUT paying for the wall, and it is the
 one class these engines render clean; test the subject by taking the wall out of the frame first.
 Then be ready to change the approach rather than the prompt: single subject, wide silhouette, bodies out of
   frame (feet, floor, texture), real footage for the bodies, or generated graphics over a real plate.
   Saying "generated bodies are the wrong tool for this subject" is a result, not a failure - a
   low-quality clip is worse than no clip when the asset carries the user's brand.

6. **Never hand the user a generation you have not looked at frame by frame.** ffprobe it, contact-sheet
   it, read the sheet, and state the verdict in the same blunt terms you would use for someone else's
   work (hands, feet, limb overlap where bodies meet, identity drift across the clip, motion continuity,
   stray text or watermark). Also check for provider watermarks the prompt asked away - prompts do not
   control what a vendor stamps on the output.

7. **Gate the money: held keys first, then a cap.** Enumerate what the machine can already call before
   proposing a purchase (the host secret store often already holds a Google/Gemini or OpenAI key that
   reaches image, TTS and video endpoints), then cap any spend as a number and log every call. Do not
   create accounts to test a route. Pricing shape matters more than the number: per-second generation,
   per-credit plans with a credit-to-dollar rate, and resellers charging a large markup for the SAME
   model - price the route, not the model. When the cheap lane is plan-locked, buy the single capability roll on the
   open lane (the cheapest tier of one short generation, needing no reference media) BEFORE any plan or
   subscription: a plan bought to find out whether a capability exists at all pays twice - once for the
   plan, and again when the test says no. Provider-verification detail: `references/provider-verification.md`.

8. **Treat synthetic-content disclosure as a per-asset parameter, never a lecture.** Realistic
   synthetic footage of a real person saying something they did not say is the disclosable case; stylised
   graphics, text cards, captions, grading and effects are generally not. Decide per asset before
   publishing and state the decision; do not moralise at the user about it.

9. **Scope every generation to a SCENE, not to a finished video.** While anything is unproven the unit
   of spend is one clip of about 10-15 seconds. A request for full runtime ("make me a 5 minute video")
   is 20+ paid calls chained before a single seam has been judged, and every weak scene poisons the ones
   chained behind it. Long runtime is an EDIT: generate proven scenes, hand off between them, assemble.
   Say the per-scene length and the scene count out loud before submitting anything, and treat a jump
   straight to full runtime as a scoping error to fix first rather than a bigger order to fill.

10. **Author the imperfection into the prompt - the uncanny valley is a TOO-CLEAN failure, not a
   too-fake one.** Footage that is 95% right reads as disturbing while footage that is stylised reads
   as fine, so the tells are smoothness, missing micro-events and un-motivated camera, not
   resolution. Fix them at the still and the prompt, before video money moves: a CONTINUITY block
   naming each subject and prop once with "Appearance and clothing never change across the sequence";
   a reference image declared as identity with "Do not recast. Do not beautify. Do not use the image
   background."; a close-up face panel that asks for "natural skin, not smoothed"; a lens block on
   every still ("35mm lens, f/1.8, shallow depth of field, visible fine film grain, muted desaturated
   color grade"); hands kept out of hero framing ("Both hands in his coat pockets"); blinks and
   stare-holds written as named beats instead of omitted; dialogue given as a director's stage sheet
   (Initial state / Primary event / End state / Cut type per timed stage) rather than as lines; and
   sound split into diegetic and non-diegetic with the symbol legend `{ }` speech, `< >` diegetic,
   `( )` non-diegetic, each non-diegetic hit timed to a named frame. Cosmetic passes (grain, edge
   blur, cinema bars) come last and lie under rule 4, not over it. The full tell-by-tell doctrine,
   with the video's own prompt wording verbatim and the frame-vs-speech provenance for every claim:
   `references/uncanny-valley.md`.

11. **Inventory the transport that already exists before authoring a provider driver.** Any pipeline that
   has generated even once has a transport: a provider object per route, a `doctor`-style subcommand that
   prints which keys are present and the per-second cost of each route, an endpoint constant, a poll and
   download path. Read and run that first (`ls scripts/`, grep for `queue.`, `predictions`, `api.`, run the
   doctor) - the model you want is usually already wired on one route, and a second driver duplicates the
   transport, splits the cost table across two files, and leaves two contradicting capability claims to
   maintain. When a provider genuinely needs its own body shape, add an ADAPTER from the direction layer to
   the existing transport (a small roll -> scene-spec converter that carries prompt, duration, resolution,
   aspect, audio and reference URLs) instead of a parallel stack, and keep ONE file as the authority on
   which models are callable and what they cost. Route inventory method: `references/provider-verification.md`.

12. **A reference the prompt builder never emits is a silent identity failure - assert the RENDERED prompt
   names it.** Project data can carry references, per-attachment roles and hosted URLs while the renderer
   quietly drops all of it, and the roll then narrates a likeness the model never saw: the output looks
   like an engine fault and the fix gets aimed at the model. Name every attachment BY POSITION in the
   rendered prompt (`Image 1 = <role>`, `Image 2 = <role>`), because order is the only handle the model has
   on an unlabelled attachment, and make the checker fail when a declared reference appears nowhere in the
   rendered text. The twin failure is the fallback: a driver that cannot send local files must REFUSE
   rather than degrade to text-to-video, or it spends the roll rendering a stranger.

13. **Match the resolution tier to what the roll is FOR - the cheapest tier can invalidate the question.**
   Capability is a property of a tier, not of the model: 480p keeps silhouette, blocking and material
   texture and destroys detail on a moving face, so an identity proof run at the bottom tier fails for the
   wrong reason and the re-roll costs more than the step up would have. Choose per roll - faceless
   insert/texture/silhouette rolls may take the cheapest tier, any roll carrying a face goes one tier up -
   and phrase the tier in the roll's own file with the reason, so a later session does not "optimise" it back
   down. Confirm the lane's ceiling before planning the final: an API that caps below the vendor's own
   composer makes the last grade-up a UI step, not a parameter. Per-roll money is the tier's per-second
   rate times the duration, and the take budget multiplies it.

14. **Prove the route exists by exercising it with a deliberately invalid credential, and take the lane's
   success condition from the SDK's own source.** A vendor's OpenAPI file can omit the model version you
   were told to use - it is often published as supplementary rather than authoritative - while the live
   endpoint serves that version fine, so a spec that lacks the path is not evidence the route is missing.
   Submit once with a fake key and read the status code: `401 Invalid credentials` proves the path exists
   and the credential is the only gap, while 404/405 means the path or the model id is wrong; nothing is
   billed either way, which makes this the cheapest capability check available. When the vendor ships an
   official SDK, read its source before writing any driver: the terminal-status set, the poll interval and
   the timeout are that SDK's contract, not guesses. A per-call HTTP timeout is not a total wait (a long
   generation survives if the client keeps polling), and terminal failures (`failed`, `cancelled`,
   `nsfw`/moderated) arrive as DATA in the payload rather than as exceptions - so the success condition is
   `status == completed` AND a url in hand, never "no exception was raised".

15. **Verify what a reference file IS before it enters a prompt - a filename is not evidence of content.**
   Convenience frames get renamed to whatever slot needed filling next (`..._studio_floor.png` written
   from a living-room frame), and every later session trusts the name. A location reference that shows
   the WRONG room is worse than no location reference: the model renders the room it was shown, so the
   borrowed frame drags its own floor, furniture and screen glow into a shot whose prose insists on a
   studio. Vision-read every asset at the moment it is designated a cast, wardrobe, material or location
   reference and say out loud what it actually shows; when no real plate of the set exists, leave that
   slot EMPTY and let the prose carry it. The gap is honest and costs nothing - the stand-in is a paid
   re-roll, and it also corrupts any later claim that the set was referenced.

16. **A vendor that ships a web composer AND an API is two lanes of one model - keep ONE renderer that
   emits both.** The composer binds references as NAMED elements (a character slot, a location slot,
   `@Name`) and usually sells a higher resolution tier than the API; the API binds the same references
   POSITIONALLY (`image_urls[0]`) and caps lower. A prompt authored for one lane lands flat in the other:
   element references nothing, positions unlabelled. Carry the lane as a flag in the renderer so both
   variants come off the same roll file instead of being hand-edited (hand-edited copies drift on the
   next roll edit), and name every composer element EXACTLY the token the prompt uses - an element called
   "Max Petrusenko" does not bind `@Max`. Element assets are not the same asset class as API references:
   use one real, full-size, single-view photograph for an element (a multi-panel character sheet reads as
   several people, and a small crop that is perfect in `image_urls` resolves to mush as an element), and
   settle in one sentence of the reference block which source wins - the plate for face, hair and age,
   the prose block for wardrobe - or the model averages the two and recasts the subject.

17. **A vendor's model family is not one capability at one price - the face question and the duration
   ceiling are PER MODEL, and the vendor states both.** A consumer composer's model dropdown carries the
   capability line verbatim: on Dreamina's, 2.0, 2.0 Fast and 2.0 Mini each read "Real human faces are not
   supported" while 2.5 does not, and the same 5 s / 720p / 9:16 roll costs 40 credits on 2.0 Fast, 85 on
   2.0 and 185 on 2.5 - a 4.6x spread for a nominally identical job. So casting is a MODEL-SELECTION
   decision, not a prompt decision: settle whether the roll carries a person before writing the shot, then
   quote the cost with the model named. Duration clamps per model as well and does it silently (2.5 to
   30 s, 2.0 Fast to 15 s), so re-read the value and the price chip after every model switch and every
   duration edit - a remembered maximum is how a cut list gets written for a roll the lane cannot produce.
   Where the ceiling does cover the whole cut, one roll can carry the labelled shots (each header timed,
   the timecodes summing exactly to the roll length); separate rolls cost the same at equal total seconds,
   so the choice is control and QC granularity versus one continuous take. Lane mechanics, the moving
   layout and the re-measure snippets: `references/dreamina-composer-lane.md`.

18. **On a composer lane, stage the roll and let the director review it before the spend control is
   pressed.** The submit arrow is the only control that spends, and on a gated account it is also the
   click that reveals the wall. Deliver in two steps: assemble the roll (model, reference mode, ratio,
   resolution, duration, prompt text, in that order), read every one of them plus the credit cost back
   out of the UI rather than out of memory, then report those exact numbers with the shot list, the price
   against the balance, and what the alternative configurations would cost instead. Press submit only on
   an explicit go - review-before-push is this user's default for any paid roll, not a special request
   he has to make twice.

19. **Prove a spend gate from the REQUEST LOG, not from the UI's reaction - a funded-looking balance can
   still sit on a closed spend path.** On an account-gated lane the submit never becomes a request: the
   client re-reads its own subscription and price objects and returns the composer to its empty state,
   which looks exactly like a broken selector and aims the next hour at the wrong cause. Mirror every
   request, press once, and count calls to the generation endpoint: zero generation POSTs alongside fresh
   credit/price/subscription reads is a gate, and no prompt, reference, ratio, duration or credit edit
   will change it. Read the account state out of the app's own XHR rather than the balance chip, which
   renders empty while loading and can be an upgrade affordance instead of a number, and treat a visible
   credit balance as spendable only once a job has actually returned. The vendor-side version of the same
   gate: quoting a cost succeeds while submitting answers a plan error, so a quote is not permission.
   Lane fingerprints: `references/dreamina-composer-lane.md`, `references/higgsfield-rest-lane.md`.

## This user's standing preferences for this class

- The presenter is GENERATED. Filming, teleprompters and camera rigs are out of scope unless the user
  asks - and a tool that requires filmed footage to clone a likeness (digital-twin-only avatar tiers)
  is unusable here no matter how good it is.
- His own existing avatar pipeline (a talking-head avatar rendered from audio, composited as a corner
  panel) is the reference implementation to reuse before building anything new.
- He names his preferred models. When he names one, wire THAT one or say plainly why it is blocked -
  do not quietly substitute a competitor he has already rejected.
- Prefer an existing published skill or tool over authoring a new one; he asks for the search to happen
  even when a home-grown version exists.
- Body-work and intimacy-adjacent subjects (dance, contact improv, somatic practice): tasteful,
  non-sexualised, body-positive framing, and no framing that reads as paid local services. Movement
  and trust, not heat.
- He rates work against a reference asset he supplies; look at the reference before prompting. When he
  supplies reference videos, tear each one down into a written shot list (cut times, width, camera
  move, where the cut lands, blocking) before writing any prompt - the references define what "good"
  means for the piece, and the frames are where those choices are visible. Sourcing footage yourself and
  turning it into a citable movement vocabulary (frame, strip, rank, verify before use):
  `references/reference-footage-study.md`.
- "Do not generate yet, make a plan" is a hard stop on spend, not a soft preference. Deliver a written
  plan with phases, the exact cost of each paid step, and a decision rule agreed BEFORE spending; then
  wait for an explicit go. Never open an account, enter payment details or start a paid run off the
  back of a planning request. A roll that is already approved in principle gets the same gate: stage it,
  read the settings and the credit cost back out of the UI, report the numbers, then wait (rule 18).
- When he pastes a list of engines, routes or prices, he is asking which to pick: answer with a ranked
  recommendation plus the reason the top one wins and why the cheap-looking ones lose (minimum top-ups,
  region eligibility, whether the version is even callable), never by taking the first or most
  prominent entry.
- "It does not work" is a request for the CAUSE with evidence, not another attempt. Stop poking the UI,
  name the gate, and show the proof in one pass - a request log with zero generation calls, the account
  state read out of the app's own XHR, the create-time plan error. A second round of selector
  experiments after he has said the lane is dead is the failure he is interrupting.
- The long-form YouTube layout is part of the deliverable: the author rides as a small circular bubble
  over the scene, and the layout SWAPS to the author centred against a real room (wood/plant background)
  with the scene shrunk to a bordered inset. Build and check that layout as a composite over media he
  already owns BEFORE generating anything - it costs nothing and it settles the frame format first - and
  because that layout fixes the top-right quadrant, write the SCENE prompts to keep it empty (subject
  biased lower-left, no face in that corner), or the overlay lands on the subject and the take is a
  re-roll rather than a crop.
  Recipe, sizes, the quadrant rule and the ffmpeg chains: `references/youtube-frame-layout.md`.
- When he is standing inside a vendor's UI asking what to upload and what the prompt is, the answer is
  the ARTIFACTS, not an explanation: the exact plate file, the element name to give it, and the
  paste-ready prompt as BOTH a local path (`pbcopy < file`) and a public URL he can open from the
  composer or his phone. He works from the vendor's page, so a local path alone leaves him
  copy-pasting by hand - and a follow-up asking for the URL is the signal he wanted one the first time.
  Host the prompt and the plates on the public prefix, then verify each URL fetches the WHOLE file
  (character count for text, magic bytes plus byte size for an image) before handing it over; a 200
  with a truncated body is how a prompt silently loses its last block. Lane mechanics for the vendor
  this comes up with: `references/higgsfield-rest-lane.md`.

- When he names a past generation workflow by a remembered name (a skill, a script, "the tool we used
  for X"), resolve it to the actual transport on disk and run its doctor before agreeing to use it -
  then say which route that name now resolves to. A name he remembers and a lane that still has
  entitlement are two different facts, and the second one is the one that decides whether the asset
  ships today.
- A visual for a post is a deliverable, not an optional extra: when the generation lane is blocked,
  say so in one line with the exact gap and ship the strongest deterministic visual the repo can
  render (a layout card from the app's own renderer at 2x, with the numbers and the claim on it) so
  the post still goes out reviewable. Never let a blocked render silently become a text-only post.

## Scripts

- `scripts/veo_generate.py` - one command to submit, poll and download a Veo clip (keeps the operation
  name, so a timeout does not re-bill the generation).
- `scripts/provider_model_probe.py` - point it at a vendor OpenAPI document (URL or saved JSON) and a
  regex; prints the matching paths, version-like tokens, and the duration/resolution/aspect enums of
  each matching request schema, so "is this model version actually callable" is one command.

## Pitfalls

1. Trusting a product page, a listicle or a prior session's summary for a capability limit. Read the
   live schema or the vendor's own doc; capability claims in roundups are frequently a year stale.
2. Chaining generations to reach the runtime you need, then trying to hide the seam in post. The seam
   is identity drift, and it is the tell viewers name first ("why does his face change").
3. Spending on a volume run before testing the subject once. The hardest cases (contact, hands,
   crowds, text in frame) fail at every price tier.
4. Touching audio after lip-sync - level, tempo, trims. It desyncs the mouth by a few frames, which
   reads as uncanny rather than as broken, so it survives review and ships.
5. Treating cosmetic grain and glare as the reason footage reads as real. If the performance, the room
   tone or the pacing are wrong, no filter fixes it and the money is already spent.
6. Quoting a price from any source other than the vendor's own page on the day you quote it, and
   forgetting that reseller routes for the same model can differ by several times.
7. Presenting an unverified generation as finished because the model returned a file. Returned is not
   verified - look at it, then say what it is. The same failure wears a cleaner disguise: terminal
   failures (failed, cancelled, moderated/nsfw) come back as data, so a client that raised no exception
   has proved nothing - read the terminal status field before calling a roll done, and exit non-zero with
   the payload when it is anything but completed.
8. Serialising local images inline (base64 data URIs) into dry-run, preview or log output. One previewed
   run then dumps megabytes per image into stdout, the useful part of the output scrolls away, and the
   transcript is unusable. Truncate every `data:` value and cap long strings in previews - the shape of
   the request is what you are reviewing, not the pixels.
9. Reading a free grant as covering the model you want. "N free tokens/credits" is normally attached to
   the PREVIOUS generation of the family, and first-party free lanes are gated by account-eligibility
   rules (country/entity) that a reseller route does not have. Check which model the grant names before
   it shapes the plan.
10. Quoting a spend figure you have not summed from the logs. When the user asks where the money went,
   add up the per-call cost fields across the call-log files, name the files, give the priced-row count
   and the model breakdown, and correct any earlier loose round-up out loud. "About $X" from memory
   turns a cost question into a trust question, and the logs always have the real number.
11. Feeding user-supplied footage into a composite or a regenerated scene without checking for baked-in
   letterbox bars. A phone clip that claims to be vertical is often a padded landscape image (measure
   the active picture band first - row mean luma), and bars left in propagate into every downstream
   composite and every scene generated from that plate.
12. Exercising a dry run with an unnamed placeholder artifact. Copying an old clip (or a stub still) into
   the real output directory is the cheapest way to drive a chained state machine without spending, but
   a byte-identical copy sitting where engine output lands reads to a later audit as output: it gets
   cited as evidence of a model, or a cleanup pass deletes it and breaks the chain under test. Name every
   placeholder unmistakably (`_DRYRUN_FIXTURE_<scene>.<ext>`), record what it copies and why, and check
   `md5` plus the container's `encoder` tag before citing any clip as an engine result.
13. Reading "too perfect / too plastic" as a post-production problem and reaching for a grain layer.
   Grain is the last and weakest of the fixes: the imperfection belongs in the still prompt (skin,
   hairline, worn wardrobe) and in the continuity block, because a generated face with no creases is
   uncanny at the source. If the first frame is not cinematic and not imperfect, re-roll the still -
   it is far cheaper than the video it would poison.
14. Handing the engine dialogue lines and an action verb. A line with no state to start from gives a
   reading, not a performance - evenly paced, never interrupted, no volume shift - which is the
   single most recognisable "AI video" tell in this category. Give it a stage sheet instead (Initial
   state / Primary event / End state / Cut type, with the interruption written in), the accent's six
   fields (speaker, region, pace, energy, emotional state, exact line) and a per-beat action list.
15. Declaring reference images in the project data and assuming the prompt carries them. Grep the RENDERED
   prompt for every declared reference before submitting; an attachment the text never names is a paid roll
   that renders a stranger, and the tell is an output that is well-composed and obviously not the subject.
16. Authoring a second driver for a route the repo already speaks (even a thin one). It duplicates the
   poll/download path, splits the per-second cost table across two files, and every later capability fix or
   model-version correction has to be made twice - and one of the two will go stale and be quoted.

17. Trusting a filename, a folder name or a prior session's note for what a reference asset contains. A
   frame extracted for one purpose gets reused for another and keeps a name that no longer describes it;
   open and vision-read the file, and grep the repo for every other roll that already points at it,
   before it becomes a reference.
18. Handing a prompt or a plate to a user who is working in a web UI as a local path. Host it, give the
   URL, and confirm the URL serves the whole file - the user asking again for "the full url" is the
   failure showing up after the fact.
19. Blaming the automation, or the account, for an overlay you have not identified. A full-viewport
   activity/promo banner mounts on its own a few seconds after load and eats clicks aimed at the app -
   some of those clicks navigate the tab away entirely, which then reads as a paywall block. Name the top
   of the stack at the click point (`elementsFromPoint`, not `elementFromPoint`) before diagnosing, and
   never suppress overlays by hiding every mask: the gate mask is the evidence you are trying to read.
20. Trusting a reference image's orientation because the file carries no EXIF orientation tag. A phone
   plate stored sideways still reads sideways to the model (`sips -g orientation` reports `<nil>` all the
   same), and a sideways location plate teaches a lying-down room for every roll built on it: rotate a
   COPY (`sips -r 90 <src> --out <dst>`), vision-confirm the horizon is level and the deck boards run
   horizontally, and only then let the plate into a prompt. Same rule one step earlier - a 29-thumbnail
   contact sheet is not a location reference; pick one real frame out of it.

## Verification checklist

- [ ] The binding constraint (max single-generation length, footage requirement, identity source,
      alpha) was confirmed from the live schema or vendor doc today.
- [ ] Audio was authored and locked before any video generation, including scripted disfluencies.
- [ ] The exact subject was tested with at least one cheap clip before any volume run.
- [ ] Every delivered clip was ffprobe'd, contact-sheeted and read frame-wise, with the verdict stated.
- [ ] Spend was bounded by a number, logged per call, and no account was created. The lane's spend path
      was proven open (a generation request actually left the browser, or the submit answered with a job
      rather than a plan error) before any roll was promised, and any gate was reported from the request
      log rather than inferred from a modal.
- [ ] The model VERSION was confirmed reachable in the API (not merely advertised in a console/UI),
      and that route's account-eligibility and minimum top-up were checked before planning around it.
- [ ] Multi-scene output: every join is a frame handoff from the previous shot, and each scene was
      frame-reviewed before submitting the next one.
- [ ] Each generation was scoped to a single scene (~10-15s while anything is unproven); no
      full-runtime generation was submitted, and the scene count and length were stated before spending.
- [ ] Chained seams were proven numerically (frame-to-frame diff), not only by eye or by a vision read.
- [ ] Before writing any provider code, the lane the repo already had was read and its doctor was run; any
      new driver is an adapter onto that transport, not a second stack, and one file is the cost authority.
- [ ] The RENDERED prompt was grepped for every declared reference (named by position), and no roll can
      silently fall back to text-to-video when a reference cannot be sent.
- [ ] Each roll's resolution tier was chosen against what that roll is for (no face-critical proof at the
      cheapest tier), and the lane's ceiling vs the vendor composer's ceiling was confirmed.
- [ ] The route was proven callable with a deliberately invalid credential (401 means the path exists,
      404 means it does not) before it shaped a plan, and the driver's success condition is the lane's own
      terminal status plus a url - not the absence of an exception.
- [ ] Every reference asset was vision-read as ITSELF before it entered a prompt, and any set with no real
      plate was left unreferenced rather than filled with a stand-in frame.
- [ ] The lane was stated out loud (composer elements vs API positions); the composer variant came off the
      same roll file, each element is named exactly the token the prompt uses, and the reference block
      says which source wins on face versus wardrobe.
- [ ] On a composer lane: the chosen model row's stated capability matches the roll (a face roll on a
      no-face model is a wasted roll), the duration ceiling is inside the model's own limit rather than a
      remembered maximum, and the credit cost was re-read after the last model or duration change.
- [ ] Nothing was submitted until the director had seen the staged settings, the cost and the shot list.

## Related skills

- `director-prompts` — the shot-level vocabulary for writing the prompt itself: 46 camera moves with
  the five-field grammar (Camera / Movement / Speed / Framing / End), angles and framing read off a
  blocking tool, 25 performance directions captured verbatim, and the story-to-shot structure. Use it
  when the question is *what the shot says*; use this skill when the question is *how the render is
  made and verified*.
- [ ] Any spend figure quoted came from summing this session's call logs, with the file paths given.
- [ ] Frame-level QC used the evidence tools, not eyeballing: OCR pairing when on-screen text carries
      meaning, a measured frame diff for any "same shot" claim, a bar probe before any framing claim
      (`references/frame-evidence-checks.md`).
- [ ] Digits were counted at 1:1 on the frame where the hand is largest, and no hand fuses, webs or
      ends inside a sleeve (hand tell, `references/uncanny-valley.md` T1).
- [ ] Identity held from first frame to last: the prompt carried the CONTINUITY block ("Appearance and
      clothing never change across the sequence") plus the named props, and the face/wardrobe read is
      identical at both ends of the clip (T3).
- [ ] Blinks, stare-holds and skin texture were authored, not omitted - a face that never blinks across
      a 10 s shot is a fail (T2, T4).
- [ ] Each diegetic cue names its source, distance and decay, and each non-diegetic hit lands on the
      frame it names - checked against the waveform, not by ear alone (T11).
- [ ] The first frame was judged as a STILL before any video spend: lens block present, background
      softer than subject, grain visible, skin not smoothed (T6, T4, T5).
- [ ] Each asset's disclosure decision was made explicitly, per asset.
