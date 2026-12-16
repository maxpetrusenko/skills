# Medium Board + Source Playlist Operations

Operational depth for reading and advancing Max's Medium article pipeline state. Pairs with the SKILL.md always-on notes.

## The Medium board is the source of truth

The Notion database `Medium` is the pipeline state machine. Every video/idea becomes a row; the `Status` select drives the column.

Status select values (the columns): `To do`, `Processing`, `Draft`, `Review`, `Ready for Medium`, `Done`, `Error`, `Won't do`.

`Draft Status` is a separate select: `Not Started`, `Draft Created`, `Approved`, `Published`, `Error`, `Completed`.

State transitions: playlist add -> `To do`; article created + link -> `Review`; published/scheduled -> `Done`.

## Query the board with the automation's own token, NOT the ntn CLI

The `ntn` CLI authenticates as a different integration and consistently 404s / `object_not_found` on this database (it sees `data_sources`, the board is a `database`). Use the automation's `.env`:

```bash
TOK=$(grep -E '^NOTION_TOKEN=' .env | sed 's/^NOTION_TOKEN=//')
DBID=$(grep -E '^NOTION_DATABASE_ID=' .env | sed 's/^NOTION_DATABASE_ID=//')
curl -s -X POST "https://api.notion.com/v1/databases/$DBID/query" \
  -H "Authorization: Bearer $TOK" -H "Notion-Version: 2022-06-28" -H "Content-Type: application/json" \
  -d '{"page_size":100}'
```

Always paginate with `start_cursor` until `has_more` is false — the board holds 200+ rows.

Key properties per row: `Name` (title), `youTubeID`, `youTubeLink`, `Medium URL` (rich_text), `Article Link` (url), `Draft Link` (url), `Status`, `Draft Status`, `Publish Date`.

## Source playlist

The active Medium-source playlist is `https://www.youtube.com/playlist?list=PLOgmJw9hZGS8` (it appears as `primaryPlaylist` in a `workflow.json`). Enumerate it fast without an API key:

```bash
yt-dlp --flat-playlist --dump-json "https://www.youtube.com/playlist?list=PLOgmJw9hZGS8"
```

## Map playlist -> article -> status ("what's left to schedule")

For each playlist item, resolve to a board row by matching the 11-char video id against `youTubeID` or the video id parsed from `youTubeLink`. Read `Medium URL` / `Article Link` / `Draft Link` for the published/draft URL (never infer a published URL from the slug alone — a row can carry a live `maxpetrusenko.com/medium/...` URL while `Status` is not `Done`).

"Left to schedule" = board rows not in `Done`/`Won't do`, plus playlist items that have no board row at all. A playlist item with no board row means it was never routed into the queue.

Before assigning a build, also check the local package dir `medium-automation/articles/<slug>/` — a video can already have a local draft (or a published URL) with no board row, so it needs finishing/promoting, not a fresh build.

## Create / update board rows

Create: `POST /v1/pages` with `parent.database_id`, and `Name` (title), `Status` (select), `youTubeID` (rich_text), `youTubeLink` (url). Add `Medium URL` / `Article Link` once a draft/hosted link exists.

Update an existing row to `Review` (article created + link) or `Done` (published/scheduled) via `PATCH /v1/pages/{page_id}`.

## GPT-5.6 adversarial scorecard is advisory, not a hard gate

The per-field minimums (Title >= 7, Subtitle >= 6, Image >= 6, TitleClaimMatch >= 7, OriginalReporting >= 6) and verdict rule (>= 8.5 pass / 7.1-8.4 revise) are guidance for the reviewer, not automatic publish blocks. A draft that clears the framework, anti-slop, cadence, and storytelling-abuse gates may advance to the human/reviewer call even on `revise`, `titleSpoilsTwist: true`, or a low field. Keep titles elegant; never force a debunk-style non-spoiler title just to satisfy the scorecard. The scorecard never adds a hard ceiling beyond the rating ceilings.

## Fleet dispatch to run the gate at scale

Before dispatching the provider-heavy build to remote hosts, probe EACH target host for BOTH the repo AND its credentials: `test -f <repo>/.env` (no `.env` = no API keys, so research/LLM steps cannot run). Check liveness first with `tailscale status` — an offline host cannot take its assigned batch; surface it and redistribute or defer, do not silently run a different split. Per the multi-host rule, never transfer credentials without asking Max; if a host lacks keys, return a crisp permission request, do not copy `.env` silently.
