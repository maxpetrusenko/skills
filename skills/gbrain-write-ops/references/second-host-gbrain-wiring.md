# Wiring a second host (Mac mini) to the same manager brain

Goal: the mini's gbrain indexes the same canonical brain markdown (repo `~/Desktop/Projects/manager`).
Engine indexes are per-host runtime state — separate PGLite per host is the intended design.

Status note: main-Mac side fully verified 2026-08-16; mini-side facts below are verified where marked,
diagnosed-from-source otherwise (the zeroentropy fix itself was NOT executed end-to-end).

## Verified facts

- Mini gbrain is 0.44.1.0 (main is 0.42.37.0; both `schema_pack: gbrain-base-v2`). Do NOT
  self-upgrade the mini without asking Max.
- `scripts/agent-gbrain` (from the repo) hardcodes `/Users/maxpetrusenko/Desktop/Projects/manager`
  in its no-request-id sync gate → on ANY other host (`/Users/maxsmacmini/...`), `sync` AND `put`
  ALWAYS require a broker request-id, even when PWD is the repo. Use the broker flow:
  `scripts/agent-broker request --action gbrain:sync --risk high --scope shared --command "gbrain sync --repo <path> ..."`,
  approve with `AGENT_BROKER_HUMAN_APPROVAL=1`, exec via
  `scripts/agent-gbrain sync --request-id "$RID" --repo <path>`.
- The manager repo is PRIVATE (`git ls-remote` from the main Mac works only because of the
  macOS keychain credential helper; `git -c credential.helper= ls-remote` hangs/fails).
  The mini's GitHub identities — SSH key (greets as `appDevelopment-tech/maxpetrusenko.com`)
  and `gh` (account `maxpetrusenkoagent`) — have NO access: HTTPS clone, SSH clone, and
  `gh repo view` all fail with "Repository not found"/"Could not resolve".
  Do NOT copy credentials to the mini. Transfer the repo from the main Mac instead (works — verified):
  `rsync -az -e ssh --delete --exclude 'build/' --exclude 'apps/' --exclude 'applications/' --exclude 'state/' --exclude 'catalog/' --exclude 'handoffs/' --exclude 'reports/' --exclude 'tests/' --exclude 'observability/' --exclude '.webtool-bench/' --exclude '.hermes/' --exclude '.gbrain/' --exclude '.openclaw/' main:~/Desktop/Projects/manager/ mini:~/Desktop/Projects/manager/`
  Working tree is ~1.3G (mostly build/ + hidden `.webtool-bench/` venv); brain/ is only ~1.6M and
  .git ~6M, so a selective mirror is tiny. rsync also carries UNTRACKED working-tree files
  (git clone would not) — required here because the 22 article pages are untracked.
- Mini data volume was 100% full (134 MiB free; `~/.hermes` = 16G). Check
  `df -h /System/Volumes/Data` on the mini BEFORE syncing — a large rsync dies mid-transfer with
  ENOSPC. Removing the transferred `.webtool-bench/` junk freed ~870M.
- Old non-git `~/Desktop/Projects/manager` on the mini: rename to `manager.bak-<ts>` before transfer.

## Diagnosed, not yet executed (mini sync embed blocker)

- Mini `gbrain sync` aborts at the embed step:
  `Embedding model "zeroentropyai:zembed-1" requires ZEROENTROPY_API_KEY.`
  `gbrain config set embedding_model openai:text-embedding-3-large` is REJECTED as a no-op
  ("[config] No --force escape: silently writing a no-op...").
- From gbrain source (oss/gbrain-global): when `embedding_model` is not stored in the mini's
  config, the sync/bulk embedder defaults to `zeroentropyai:zembed-1`, and the embed pipeline
  IGNORES the DB-plane config value — it reads the FILE plane `~/.gbrain/config.json`
  (`"zeroentropy_api_key": "..."`) or env `ZEROENTROPY_API_KEY`. CLI's own suggested remedies:
  export `ZEROENTROPY_API_KEY`, add `zeroentropy_api_key` to `~/.gbrain/config.json`, or re-init
  the mini DB with an OpenAI embedder (`gbrain reinit-pglite --embedding-model openai:...`).
  Until one is applied, `gbrain sync --no-embed` imports pages but they are NOT searchable.
- Consequence: mini search verification (`gbrain search 'hermes analyst'`,
  `'google wants the moment'`) was NOT achieved — the parent should apply a key/embedder fix
  and re-run the broker sync before trusting mini search results.
