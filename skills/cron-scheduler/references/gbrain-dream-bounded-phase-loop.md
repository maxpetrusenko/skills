# Bounded `gbrain dream` for Hermes cron

Use when a `gbrain dream` cron job must complete well inside its slot (no_agent
script, 3600s ceiling).

## The trap

One `gbrain dream --source default --json` process is not bounded in practice:

- The `embed` phase spins forever on this box. With OpenAI embeddings out of
  credit / the 127.0.0.1:14322 vault proxy refusing, the stale-chunk walk burns
  ~100% CPU and emits no progress line. Measured: `GBRAIN_EMBED_TIME_BUDGET_MS=180000`
  did not abort it (still spinning at 6+ min), and it also ignored SIGTERM
  (`timeout 900` needed SIGKILL). `gbrain doctor` shows the corroborating
  `sync_failures` entry: `[embed(openai:text-embedding-3-large)] Failed after 3 attempts`.
- `propose_takes` is LLM-backed and stalls 20s → 16min depending on provider state.
- A cycle killed mid-phase leaves the 5-min DB row in `gbrain_cycle_locks`; the
  next cycle then returns `{status:"skipped", reason:"cycle_already_running",
  phases:[]}` for every phase — a silent no-op run that exits 0.

## The shape that works

Run the cycle **phase by phase** (`gbrain dream --phase <p>`), in `ALL_PHASES`
order from `src/core/cycle.ts`, minus `embed`:

```
lint backlinks sync synthesize extract extract_facts extract_atoms
resolve_symbol_edges patterns synthesize_concepts recompute_emotional_weight
consolidate propose_takes grade_takes calibration_profile
conversation_facts_backfill enrich_thin skillopt orphans schema-suggest purge
```

Rules:
- `timeout --kill-after=10 <cap> gbrain dream --source default --phase <p> --json`
  (GNU timeout from coreutils; SIGKILL matters — see above).
- Global deadline: compute `left = deadline - now`; skip (don't truncate) phases
  when `left < 30`, and clamp each phase cap to `left - 10`.
- Retry a phase whose JSON `reason == "cycle_already_running"` (25s, up to 3
  tries) before calling it skipped; never arm the skip-if-recent marker when a
  phase was lock-skipped.
- Exclude `embed` by default; keep an opt-in `--full` that runs it under its own
  hard cap. Stale chunks stay stale until embedding credit returns — that is the
  pre-existing state, not a regression.
- `cd "$HOME"` first: cron starts the script with an unusable cwd and gbrain's
  git probes then print `fatal: Unable to read current working directory`.
- Write a `~/.hermes/state/<job>.last-success` marker (`epoch key=value`) and
  skip early when it is younger than the guard window; parse the epoch as
  `awk '{print $1}'`, never by stripping all digits from the file (the digits in
  `elapsed_s=247` corrupt it).

Working implementation: `~/.hermes/scripts/weekly-gbrain-dream.sh`
(job `06baa9fe7ef6`). Real measured cost with this shape: **~243s**, 16 phases
ok, 4 fail (pre-existing TCC/no-commit on the `manager` brain source), 1 timeout
(`propose_takes`, capped at 180s).

## Verifying without waiting a week

```
hermes cron run <job_id>     # runs on the next tick, blocks until done
ls -lt ~/.hermes/cron/output/<job_id>/ | head -3   # newest .md is the proof
```

Check `last_status`, `last_error`, `failure_streak` in `~/.hermes/cron/jobs.json`
afterwards. `hermes` lives at `~/.hermes/hermes-agent/.venv/bin/hermes`.

`lint`/`backlinks`/`sync`/`extract` failing with `EPERM: operation not
permitted, scandir '/Users/maxpetrusenko/Desktop/Projects/manager'` is macOS TCC:
cron-spawned processes cannot read Desktop. Not a dream bug; fix by granting
Full Disk Access to the gateway binary or moving the brain off Desktop.
