# Verifying a generation provider before you commit

Prices and limits in this space move monthly, so this file is the METHOD plus the shapes to expect -
re-read the vendor page on the day you quote a number. Anything marked observed was read from the
vendor's own page or schema; treat it as needing re-verification, not as a current price.

## 1. Find the machine-readable truth first

| What you need | Where it actually lives |
|---|---|
| Max length in ONE generation | API schema (`duration` / `duration_ms` max) or the API reference page |
| Resolution and aspect support | schema enum on the same object |
| Whether it needs filmed footage | the avatar/tier name and its own doc page (digital-twin tiers do) |
| Whether it emits alpha | almost never - assume no, and verify explicitly |
| Identity source | schema field (`start_image`, `reference_images`, `face_id`) |
| Real price | vendor pricing page, or the estimate/quote endpoint if the product bills in credits |
| What a router resells | the router's own schema lists every proxied model |

SPA pricing pages frequently return no text to an extractor. When that happens, do not accept a search
snippet as the price: try `docs.<vendor>.com/llms.txt`, the API reference, or the OpenAPI document, and
say "unverified" for anything you could not read at the source.

## 2. The exact verification calls

```bash
# OpenAPI schema (the highest-signal artifact a vendor publishes)
curl -s https://api.<vendor>.com/v3/openapi.json -o /tmp/spec.json
python3 - <<'PY'
import json
d = json.load(open('/tmp/spec.json'))
for name, sch in d.get('components', {}).get('schemas', {}).items():
    props = sch.get('properties') or {}
    if 'duration_ms' in props or 'resolution' in props:
        print(name, {k: props[k].get('maximum') or props[k].get('enum') for k in ('duration_ms','resolution','aspect_ratio') if k in props})
PY

# docs index, when a vendor publishes one
curl -s https://docs.<vendor>.com/llms.txt | head -50
```

## 3. Pricing shapes to recognise

- **Per second of output** (video models). The number to compare is cost per finished minute, including
  re-rolls - practitioners report keeping roughly one in three to one in nine generations, so multiply.
- **Per character** (voice). An 8-minute spoken script is roughly 7-8k characters; do the arithmetic
  before choosing a plan.
- **Credits with a plan**. Convert credits to dollars yourself and keep the conversion in the notes; a
  plan's headline price is not the unit price.
- **Reseller markup**. The same underlying model can be sold at several times another reseller's rate -
  observed spread on one model was roughly 4-5x between two routes. Price the route.
- **Gating**. "Unlimited" plans are frequently console-only and exclude API/MCP usage; check that the
  API is on the plan you are buying, not just above it.
- **Expiry and retention**. Credits can expire, and generated files are typically retained only days
  before deletion - download to your own storage (R2) immediately rather than referencing the
  provider's URL.

## 4. Capability questions that decide the architecture

Ask these in this order, and stop at the first one that fails:

1. Can it take the identity source I actually have (one still? only filmed footage?)?
2. Can it produce my FULL runtime in one generation (else: identity seam)?
3. Does it output my aspect and resolution natively (else: crop/upscale loss)?
4. Does it have a real API usable from a script (not a UI-only product)?
5. Does the consent flow accept MY authorization to clone MY OWN likeness (most vendors support this;
   some require a spoken passcode that expires in minutes, some gate it to enterprise tiers)?
6. What is the cost per finished minute at the plan I would actually buy?

## 5. Consent and likeness, as a build parameter

Cloning the user's OWN likeness is the case every vendor supports; cloning a third party needs that
person's documented consent and is usually gated behind a verification step. Check the flow before
promising a result, because a consent step that needs a live video call or an expiring passcode changes
what can be automated today versus what needs the user in the loop.

## 6. Model-version doors - is the version you want actually callable?

A console or marketing page advertising a model version is not the same as its API serving that
version. Confirm reachability, eligibility and unit price for the ROUTE before a test is planned
around it. Re-verify every number on the day you quote it; treat the rows below as shapes, not prices.

| Door | Endpoint / auth shape | Notes that decide it |
|---|---|---|
| First-party (e.g. a ByteDance/ModelArk-class platform) | `POST <region-host>/api/v3/contents/generations/tasks`, `Authorization: Bearer <key>`, poll `.../tasks/{id}` -> `content.video_url` (+ `last_frame_url` with `return_last_frame: true`) | Cheapest official unit price, but a token-billed model means you do the token->seconds conversion yourself (it is resolution-dependent). Region matters: one region carries video, another may carry chat/image only. Account eligibility is by country/entity list - an unlisted country cannot open the free lane at all. |
| Replicate-class aggregator | `POST https://api.replicate.com/v1/models/<owner>/<name>/predictions`, `Authorization: Bearer <token>`, poll the returned `urls.get` | Lowest-friction door for a first probe: no minimum top-up, accepts local images inline (data URI) and a last-frame input for scene chaining. |
| Queue routers (fal-class) | `POST https://queue.fal.run/<model>`, `Authorization: Key <key>`, `status_url` -> `response_url` -> `{"video": {"url": ...}}` | Image/audio references are usually free; VIDEO references bill input + output seconds, which quietly multiplies the cost of a reference-driven shot. Requires public URLs, so serve local files over a tunnel. |
| Cloud variants (Atlas-class) | submit + poll, flat per-second across resolutions | Can be the cheapest large-resolution rate and still lose: a $25 minimum top-up is ~20x a one-clip probe. Check the floor, not the rate. |
| Reseller marketplaces (WaveSpeed/reAPI/Kie/EvoLink/MuAPI-class) | per-run or per-second, own auth | Same underlying model at several times the spread; price the route against the first-party and aggregator doors before using one. |
| Router with a web product (Higgsfield-class) | `POST https://api.<router>.ai/<vendor>/<model-path>`, `Authorization: Key <id>:<secret>`, poll `status_url` | The router's public spec may expose only the PREVIOUS version of a family (`.../v1/pro/fast`, `.../v1/lite`) while its console sells the new one as web/MCP. Their per-second menus also list other vendors' engines more cheaply - those are UI rates, not API rates. |

Other rules that fall out of the same check:

- Free token/credit grants usually name the previous generation of the family. Read which model the
grant attaches to before it shapes the plan.
- Never install a vendor's npm/global CLI to reach an API when its postinstall downloads an unverified
  release binary and spawns it with the inherited environment - it hands every secret in the shell to a
  third-party executable. Call REST directly.
- Retention is short (days, not months) on these routes: download each clip immediately and log the
  spend per call.

## 7. Which lane is live on THIS machine, and what a roll costs

Run the pipeline's own doctor before quoting anything - it is the single source of truth, because a key
can be present in a secret store and still not reach the process that spends.

```bash
python3 scripts/<pipeline>.py doctor        # provider, model id, env var name, per-second cost
```

Two traps that make a live route read as dead:

- **A commented-out key line reads exactly like a configured one.** Hidden secrets live in
  `~/.hermes/.env`-style files where the interesting lines are commented out (`# FAL_KEY=...`). The doctor
  reports the route missing, and the fix is one character in that file, not a purchase - so before
  proposing a new account, grep the env file for the variable NAME and read whether the line is live.
  Never print the value; the masked line is enough to see the state.
- **The one live paid route may be the one that cannot carry a likeness.** Eligibility is not price: a
  held Google/Gemini key reaches video endpoints that take text and a first frame but no reference images,
  so it is a fallback for plates and b-roll, not for an identity roll. Enumerate live routes, then answer
  "can it take my identity source" per route (section 4) before calling anything unblocked.

Same model, four routes, and the spread is the reason to price the ROUTE:

| Route shape | Auth | Per-second shape to expect |
|---|---|---|
| Queue router (fal-class), reference-to-video | `Authorization: Key <key>` | highest of the aggregators, image/audio refs free |
| Aggregator (Replicate-class) | `Authorization: Bearer <token>` | lower per-second, no minimum top-up, accepts inline images |
| First-party platform (ModelArk-class) | `Authorization: Bearer <key>` | cheapest listed rate, region/eligibility gated, token-billed |
| Vendor's own API (router with a web product) | `Authorization: Key <id>:<secret>` | promo and list rates move; the composer adds a resolution the API does not sell |

So the arithmetic to state before asking for a go is one line per candidate route:
`rate_per_s x duration x take_budget`, cheapest-first, with the resolution the roll actually needs. A
10-second roll spans an order of magnitude across those routes, and the cheapest one is frequently the one
that cannot be bought today (eligibility, minimum top-up) - say so in the same sentence as the number.
