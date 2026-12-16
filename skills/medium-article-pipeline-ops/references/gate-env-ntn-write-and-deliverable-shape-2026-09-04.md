# Gate-LLM env, ntn write-auth, and deliverable shape (2026-09-04)

Three durable, reusable lessons from the 2026-09-04 session on the full 47-video medium-automation pipeline. These are class-level — they recur across every article build, gate run, and Notion sync.

## 1. The gates falsely FAIL unless the LLM env is sourced (root cause of "gate never passes")

The `medium-claim-verification-gate.py` and the scorecard-driven `medium-adversarial-gate.py` (and any gate that needs an LLM verdict) read `MEDIUM_LLM_BASE_URL` / `MEDIUM_LLM_KEY` (or `MEDIUM_LLM_API_KEY`) / `MEDIUM_LLM_MODEL` / `OPENAI_API_KEY` from the environment (with a Doppler fallback `_doppler_secret("OPENAI_API_KEY")`). **If those are unset, the gate runs deterministic-only and reports BLOCKED_LLM / LLM_ERROR / a false FAIL** — it never truly verifies. This is why workers kept reporting "claim-verification FAIL" and "adversarial BLOCKED" on different articles: same cause, not content problems.

- All paged gates have this env fallback chain, so a worker that runs them in a clean subprocess is NOT automatically set.
- **Fix before every cohort:** `source /tmp/llm-env.sh` (created once from `doppler secrets get OPENAI_API_KEY -p api_keys -c dev --plain`), then sanity-check `echo $MEDIUM_LLM_KEY | wc -c` is ~164, not empty. The gate's `defaults` are `MEDIUM_LLM_BASE_URL=https://api.openai.com/v1` and `MEDIUM_LLM_MODEL=gpt-4o`, but the KEY is the gate.
- **Embed in every worker dispatch prompt:** "FIRST source the LLM env or the claim-verification/adversarial gates run deterministic-only and falsely fail — `source /tmp/llm-env.sh`, verify `echo $MEDIUM_LLM_KEY | wc -c` is ~164." (Do NOT rely on it being present in the parent shell; subagents get a clean env.)
- Once sourced, the gates do real work and surface genuine issues: a citation URL that doesn't back the adjacent claim, a weak/spine-less opening, an insufficiently-earned ending. Treat those as real editorial fixes — pass the exact offending line (`claim-verification` prints it) and instruct the worker to swap/soften/drop the mismatching citation, not to phrase around the gate.

## 2. ntn CLI writes fail with 403 unless you drop the read-only openClaw token

The Notion Medium tracker DB (`6d5d0af8-a0b9-4618-a071-81652bd3c0e5`, data_source_id `52ef8d3f-d097-4e53-a0e7-a0773ff1758b`) is read-only via the openClaw integration. The Doppler `NOTION_API_KEY` **is** the openClaw token, so if you export it, `ntn` authenticates as `openClaw` (bot) and every `PATCH /v1/pages/<id>` returns `403 restricted_resource`.

- A stored **user OAuth token** (`Notion CLI` bot, `...@student.42.fr`, user 'person') IS present and CAN write. It is masked whenever the openClaw env vars are in the environment.
- **Fix before any write:** unset the masking vars so `ntn` falls back to the stored user session:
  ```bash
  unset NOTION_API_TOKEN NOTION_TOKEN NOTION_API_KEY NOTION_OPENCLAW_TOKEN notion_openClaw_token
  export NOTION_API_TOKEN=""
  ntn whoami   # must show 'Notion CLI ... person', NOT 'openClaw'
  ```
- **Then the write payload must go via a temp file:** `-d @/tmp/patch.json`. `-d @file` works; a bare `-d '<json>'` inline string also works, but `-d @/tmp/../patch.json` with a stale/relative path gives `Invalid JSON from stdin`. So always write the JSON to an absolute temp path and pass `@` + absolute path.
  ```bash
  echo '{"properties":{"Status":{"select":{"name":"Done"}}}}' > /tmp/patch.json
  ntn api -X PATCH "/v1/pages/<id>" -d @/tmp/patch.json </dev/null
  ```
- **Status select options** (schema from `/v1/data_sources/<ds>`): Review, Done, Won't do, To do, Processing, Error, Ready for Medium, Draft. There is a SEPARATE `Draft Status` select with Not Started / Draft Created / Approved / Published / Error / Completed — don't confuse them.
- **Batch-loop pitfall:** `ntn api` reads stdin when stdin is not a TTY. In a `while read` loop that consumes a file on stdin, the first `ntn` call exhausts the rest of the id list. Pass `</dev/null` to every `ntn api` call inside a loop.
- **Verification is read-back, not shell grep on the PATCH output.** The page's property set literally contains an `errorMessage` field, so `grep -q error` flags every successful patch as a failure. Instead re-query `ntn datasources query <ds> --json` and count `Status == Done`.

## 3. Deliverable shape for "give me all articles" — a title+URL table, not a gated list

Max does not want a gate-clean whitelist when he asks for the article list. Deliver a **table of every package: title + local `https://www.maxpetrusenko.com/medium/<slug>/` URL**, grouped by build state (live 200 / built-but-404 / not-built). He forwards it to other agents to gate themselves. Extract the title from `article-medium.md`'s first `## ` line, verify live URLs with curl, and for not-built rows give the working title/outline + target URL + YouTube ID. Put real gate statuses (PASS/FAIL/BLOCKED) in a column when you ran them, but ship the table regardless.

## Also staged this session

- **Transcript staging tooling:** the VTT->md converter is `~/.hermes/skills/medium-article-from-source/scripts/vtt2md.py` (NOT `~/.hermes/scripts/`) and takes TWO positional args `(input.vtt, output.md)` — `python3 .../vtt2md.py in.vtt out.md`, not a stdout redirect. YouTube 429s recur on subtitles; pace downloads ~3-4s apart and retry stragglers after a longer wait (~25s). Package dirs must be named `youtube-<name>-<normalized_id>` (strip non-alnum from the ID) to avoid the leading-dash/`tr` flag bug that creates a trailing `-` dir.
- **Playlist reconciliation:** match playlist video IDs to packages by normalizing (lowercase, strip hyphens/underscores) BOTH sides; the naive slug-tail regex over-matches (reports already-built videos as gaps) because IDs like `iy-UW2gmnVI` map to slug `...iyuw2gmnvi`. Confirm ambiguous matches by `ls -d` the candidate package, not by regex.
- **Machines:** active worker fleet this session = macbook-pro-3 (this Mac, 'pro'), maxiclaw/mini, and a linux VPS. uniclaw has been offline 64d (SSH fails). Do not fabricate a 4-machine fan-out the fleet can't actually do; be honest about the real reachable set.
