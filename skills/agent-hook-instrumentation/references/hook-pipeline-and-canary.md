# Hook data plane: producer → spool → drainer → sink, and the canary that certifies it

## Shape

```
runtime → minimal producer → raw spool → drainer → canonical/redacted sink (JSONL) → query
```

The producer is deliberately stupid: read bytes, write them unchanged, exit 0. No parsing, no
redaction, no normalization, no network, no interpreter startup, no branching on payload
content. Everything intelligent happens after capture, because a blocking hook's budget is a
few tens of ms and an overrun is recorded as a FAILED tool call.

## Producer stub (shell)

```sh
[ $# -ge 2 ] || exit 0
spool=${HOOK_SPOOL:-$HOME/.hermes/hook-spool}
agent=$1; hook=$2
tmp="$spool/pending/.in.$$.tmp"; final="$spool/pending/$agent.$hook.$$-$RANDOM$RANDOM.json"
cat > "$tmp" || { rm -f "$tmp"; exit 0; }
mv -f "$tmp" "$final" || { rm -f "$tmp"; exit 0; }
exit 0
```

- Pass the agent and event name on the **command line**, not read from the payload: the
  payload's own event field is missing or differently spelled in some dialects (Codex legacy
  `notify`), which is how a whole runtime gets silently dropped.
- The file's **nanosecond mtime is `received_at`** (BSD `date` has no `%N`, `sh` has no
  `$EPOCHREALTIME`); the **filename is the `ingest_id`**. Record `clock_source: spool_mtime_ns`
  so receipt time is never confused with payload time.
- Exit 0 always. An observer must never block a tool call; a producer that cannot write drops
  the event and the canary is what notices.

## Spool states and failure semantics

| state | meaning | invariant |
| --- | --- | --- |
| `pending/` | captured, not yet in the sink | a kill here must lose NOTHING |
| `processed/` | in the sink, verified | never re-processed |
| `failed/` + `<id>.error` | unparseable or rejected | bytes preserved verbatim, never deleted |

- Malformed payload → `failed/` with a reason sidecar. It must never disappear.
- Append failure → the item STAYS in `pending/`; consuming it would lose the event.
- Duplicate producers → both kept, the later one marked `duplicate_of`, never dropped.
- Duplicates are marked, not deleted: hooks legitimately fire several times per turn.

## Exactly-once across a crash

Append-then-move is two steps, so a kill in between re-appends. Do not try to narrow the
window — close it with identity:

```python
# at the start of each drain run
already = {e["ingest_id"] for e in read_sink_lines()}
for item in pending:
    env = canonicalize(item)
    if item.name in already:          # crash after the append, before the move
        move(item, processed); stats["recovered"] += 1; continue
    crash_point("after_normalize")    # kill here must lose nothing
    append(env)
    crash_point("after_append")       # kill here must duplicate nothing
    move(item, processed)
```

Make it testable instead of racy: a crash-injection env var checked at the two named points,
with the process exiting hard at that point. Prove all four: kill before append → the event
appears exactly once after restart; kill after append → `recovered: 1`, `canonicalized: 0`,
still one line; a spool item restored from a backup → recovered, not appended twice; and two
genuinely different events → recovery keys on identity, so neither is swallowed.

## Sink invariant

```
raw spool may hold secrets  →  canonical sink must not  →  external exporter reads canonical ONLY
```

Redact before the canonical write, keep the verbatim bytes reachable only in the spool, and
carry `raw_ref` (`spool:<ingest_id>`) plus `raw_sha256` so the original is recoverable and its
integrity checkable. Test the invariant, not the regex: a test that pulls a known secret
through the chain and asserts it is absent from every canonical line, plus a test asserting the
sha256 of the recovered raw matches. Cost/pricing is a report-time join, never an envelope
field — assert no cost key exists anywhere in the sink.

## Canary: the definition of "wired"

One command, one nonce, all the way through. It refuses to report success for an unwired
runtime (exit 2 with the reason) instead of pretending.

Check list: runtime exited 0 · producer fired (fresh spool items) · nothing left in `pending/`
· nothing in `failed/` · nonce reached the canonical sink · session identity present and unique
for the run · tool-call id present · pre/post pair share the tool-call id · expected event set
covered · usage joined · token accounting non-zero · no event flagged duplicate · turn rollup
== 1 · no cost field · the sink is the real default, not a scratch dir.

Every run writes `docs/canary/<agent>-<utc>.json`. A test then enforces that a runtime marked
`wired: true` has a passing evidence file whose recorded spool is the real one — that is what
makes "this runtime is wired" a checkable claim instead of an assertion.

## Identity and usage keys per dialect

| | session | turn | tool call | usage |
| --- | --- | --- | --- | --- |
| Claude Code hooks | `session_id` | `prompt_id` (NO `turn_id`; absent from SessionStart) | `tool_use_id` | `input_tokens` EXCLUDES cache → sum `input + cache_read + cache_write` |
| Codex modern | `session_id` | `turn_id` | `tool_call_id` | OpenAI counts are already inclusive |
| Codex legacy `notify` | `thread-id` | `turn-id` | — (turn-granular) | — |
| Cursor hooks | `session_id` | `generation_id` (equals `session_id` and `conversation_id` in every capture → turns are session-granular today) | `tool_use_id` | none in the hook payload; `-p --output-format stream-json` stdout carries `inputTokens`/`outputTokens`/`cacheReadTokens`/`cacheWriteTokens` |
| Hermes in-process | `session_id` | `turn_id` | `tool_call_id` | in-process, no join needed |

Rules this table exists to enforce:

- Enumerate dialects from CAPTURED payloads, never from docs or memory; dispatch on a field
  you can prove, keep the unknown dialect verbatim.
- Sum cache into input for Anthropic: reporting the raw `input_tokens` on a cache-heavy session
  undercounts by orders of magnitude (a live turn read 2 raw vs 27126 with cache added).
- Claude's per-turn identity is `prompt_id`. Unmapped, Claude events have no turn at all and no
  rollup can count them.
- One turn can arrive through two dialects with different key names (a hook `Stop` event and a
  legacy `agent-turn-complete` for the SAME session and turn). Keep both, share `turn_key`.

## Wiring a runtime, and its revert

- Add the producer as a **separate hook entry**; never merge it into an existing fail-closed
guard's entry, so the decision path is bit-identical to before.
- Back the config up first (`settings.json.bak-<timestamp>`) and record the exact entries plus
the one-line restore command in a wiring-status doc. Reversibility is part of the deliverable.
- Prefer per-runtime evidence: a real session, a real payload, a nonce in the sink. Fixtures
from synthetic payloads agree with your schema by construction and prove nothing.

## Running the gate

Run the suite unpiped (`python3 -m unittest discover -s tests -p 'test_*.py'`) and read the
`OK` / `FAILED` summary: piping through `grep` makes the pipeline's exit status grep's, so a red
suite can read as green. Use the interpreter that has the project's stdlib deps (`tomllib`
needs 3.11+, while a system `python3` may be 3.9).

## One command that proves the definition of done

Wire the whole DoD into a single entrypoint (`scripts/verify_all.py`) that runs, in order: unit
tests → every live canary from a fresh shell → the cross-runtime integration pass → the coverage
gate → the strict sink query. It writes one machine-readable `VERIFICATION.json` (per-step rc,
seconds, plus the integration/coverage summaries) and exits 0 only when every step passed. A
reviewer then re-proves the whole claim with one command instead of trusting a summary, and a
step that silently stops running shows up as a missing row.

## Evidence hygiene (the parts that made a green suite lie)

- **One id per runtime, everywhere.** The producer argv, the payload marker, the dialect name,
the canary spec key and the evidence filename must be the same string. When two diverge, the
report calls the runtime an undeclared emitter and its events land in a bucket nobody gates.
- **Evidence filenames carry the stamp.** `<runtime>-<UTCSTAMP>.json`, matched with a pattern
that requires the stamp. A prefix glob is not enough: `<runtime>-*.json` also matches
`<runtime>-<longer-id>-<stamp>.json`, so "latest evidence" can resolve to a retired id's file.
When renaming a runtime id, move the old evidence aside (`docs/canary/legacy/` + README) instead
of leaving files that still match the new glob.
- **A gate must not enumerate its own inputs.** Every place that answers "which runtimes are in
scope/wired" reads the canary spec. Hand-kept copies go stale and the gate they feed passes by
skipping.
- **Fresh-shell means a real terminal, plus assertions.** Clean env = login-shell `PATH` + login
identity (`USER`, `LOGNAME`, `SHELL`, `TERM`, `LANG`, `TMPDIR`, `HOME`), with test and credential
vars actively excluded and the exclusions recorded in the evidence (`env_policy`,
`inherited_leaky_keys`). `env -i` with `PATH`/`HOME` alone makes an authenticated CLI report
"not logged in", i.e. the harness fails and the runtime looks broken.
- **Scope shared-resource checks to this run.** On a spool other processes write to,
"nothing left unprocessed" fails at random; only items carrying this run's nonce or runtime
marker count as lost, and the drain waits briefly for the runtime's last event (`sessionEnd`
commonly lands just after the process exits) instead of failing on the first pass.
- **The append-only sink is history.** Pre-fix envelopes keep their old attribution and old
schema; do not rewrite them to make a report pretty. Say so where the report is read, and let
current writes carry the corrected fields.
- **Verification documents get their numbers from artifacts.** File list, suite summary,
fixture counts and gate totals are pulled from the repo at write time; numbers recalled from
memory are the fastest way to ship a document that contradicts the code next to it.
