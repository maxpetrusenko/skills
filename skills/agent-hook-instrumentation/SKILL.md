---
name: agent-hook-instrumentation
description: Use when wiring lifecycle hooks across agent CLIs.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hooks, telemetry, normalization, otel, redaction, multi-agent]
    related_skills: [hermes-agent-operations, hermes-fleet-config-rollout, codex, claude-code]
---

# Agent Hook Instrumentation

Use when work touches lifecycle hooks across more than one agent runtime (Claude Code, Codex, Hermes, opencode and friends): emitting tool/session telemetry, normalizing hook payloads into one schema, redacting at the hook boundary, gating tool calls, or answering "make all my agents do X at hook time".

Core shape: **one envelope, N thin callers.** A second implementation per runtime is the drift bug you will spend the next month debugging.

## Procedure

1. **Survey the surfaces first, into a file.** Per runtime record: config file, event names, stdin payload keys, whether the hook can block, whether it can rewrite `tool_input`, whether async is allowed. Keep the survey (`SURFACES.md`) as the plan's grounding — designing a schema before the survey produces one no runtime can fill.
2. **Enumerate the real scope from the machine, never from memory.** Count the runtimes/targets with a command and put the output in the plan:
   `for c in claude codex hermes cursor-agent opencode gemini droid; do command -v $c; done; ls -d ~/.claude ~/.codex ~/.hermes ~/.cursor ~/.config/opencode ~/.gemini ~/.continue 2>/dev/null`
   A scope sized for the runtimes you *remembered* under-covers; this command is the cheapest guard against shipping a plan that misses half the fleet.
3. **Reuse check before designing anything custom.** Existing standards/tools that already cover most of this: OTel GenAI semantic conventions (`gen_ai.*`, agent/tool/provider spans) and each runtime's native export (Claude Code can emit OTel via `OTEL_EXPORTER_OTLP_ENDPOINT` / `OTEL_METRICS_EXPORTER`). Rule: no custom build until the plan names the standard or tool that covers the need, or states why none fits. Record adopt / partial / skip per field.
4. **One envelope, versioned.** Field classes worth carrying: `ts` + `ts_source`, runtime + runtime version, session/turn/correlation ids, tool name (canonical + raw), outcome status (canonical + raw), paths (raw only), model (canonical + raw), usage/cost, redaction state, and the **untrimmed raw payload**. Normalized fields sit *beside* the raw value, never replace it.
5. **Canonicalizers are pure functions, one per field class, no I/O.** Unmapped input stays in `raw`, and the unknown-tool policy is the *most restrictive* one in every runtime — a runtime with no mapping entry must never silently skip the guard its peers apply.
6. **Wire each runtime with a thin caller to the single shim; distribute and make it discoverable as a separate layer** (see `references/agent-cli-hook-surfaces.md`). A tool no agent knows about is unshipped.
7. **Prove each runtime with a real captured payload** (fixture from an actual run), never a synthetic one — synthetic payloads agree with your schema by construction and prove nothing.
8. **Run the cross-cutting integration pass before shipping** (see gates); per-runtime green is not system green.

## Always-on gates

- **Never rewrite `tool_input` in a normalization hook.** Normalization changes what gets *logged*, never what *runs*: a path/quoting/symlink change alters the bytes written and makes the approval the user saw differ from the bytes executed.
- **Nothing slow or crash-prone in a blocking hook.** Fail-closed runtimes (Hermes `pre_tool_call`) turn a slow or crashing normalizer into a broken agent. Measure hook wall time; keep it tens of ms; push real work to post-event hooks.
- **Keep precision on dates.** A date-only value (`03/17/2025`) normalized to `T00:00:00Z` invents both a time and a locale. Carry precision/offset and always record `ts_source` so receipt time is distinguishable from payload time.
- **Redact everywhere or nowhere.** One runtime redacting while others do not leaks the same secret through the runtimes that don't. Same policy, all callers.
- **Version the envelope.** Without a schema/version field, older lines become unjoinable the moment a runtime changes its payload.
- **Cross-cutting integration pass is mandatory.** All per-runtime gates green does not prove the seams work. Required set: contract test over every runtime's fixtures (no silently-null required fields), cross-runtime id chain (session→turn→tool→api) resolvable, one report query whose per-runtime counts match the source systems for the same window, a coverage gate that FAILS when an enumerated runtime has no emit path, and replay of golden envelopes. This pass blocks the ship.
- **"Wired" means canary-proven, not hook-present.** The definition of wired is one command that injects a unique nonce into a REAL runtime invocation and requires that exact nonce to emerge from the canonical sink. "The hook script executed" and "a spool file appeared" are not evidence: a producer can write junk, a drainer can crash, a sink can be empty. The canary passes only when the whole set holds — expected event set covered, one session id for the run, pre/post tool pair sharing the tool-call id, usage joined, turn rollup == 1, no event flagged duplicate, no cost field. Scope the checks by SESSION ID, not by nonce: session-boundary events (session start, stop) never contain the prompt or tool input, so a nonce-only check false-fails a run that actually captured everything. Have the harness print and record the spool/sink paths it used and refuse to certify the real wiring if the sink is not the default one.
- **Identity comes from the payload, never from the config that carried it.** Runtimes cross-wire each other's hook configs (cursor-agent executes `~/.claude/settings.json` entries with Cursor's own payloads), so deciding the emitter from the filename or config both mislabels the event and double-counts the turn under two namespaces (`claude|<session>` and `cursor|<session>`). Derive the emitter from payload markers — and from more than one, so losing the version field cannot silently return an event to the carrier — and record the config as `carrier`, which is evidence to keep, not identity.
- **Keep exactly one source of truth for the wired set.** A second hand-kept list (a report's own runtime table, a plan's literal fallback set) goes stale the moment a runtime is wired, and the gate it feeds passes by omission: the runtime is skipped, so "no wired runtime is silent" is green over a runtime that is not being checked at all. Every consumer derives wired-ness from the canary spec.
- **Anchor evidence to the runtime that produced it.** Name evidence `<runtime>-<UTCSTAMP>.json` and match with a pattern that requires the stamp; a loose `<runtime>-*.json` glob also matches a longer sibling id's older runs, so a gate can certify today's runtime with a different runtime's evidence.
- **A "fresh session" proof is a real terminal environment, not an empty one.** `env -i` with `PATH`/`HOME` alone strips `USER`, `LOGNAME`, `SHELL`, `TERM`, and a CLI whose credential lookup keys on the login identity answers "not logged in" in a second — which reads as a broken runtime and is a broken harness. Build the clean env from the login shell (its `PATH`) plus login identity, and FAIL the run if test or credential vars (`HOOK_*`, proxy vars, `*_API_KEY`, `*_OAUTH_TOKEN`, config-dir overrides) came along.
- **Scope shared-resource checks to what this run produced.** On a shared spool the calling session keeps writing during the run, so "nothing left unprocessed" fails healthy runs at random; judge only items carrying this run's nonce or runtime marker, and re-drain on a short settle loop rather than declaring the payload lost after one pass.
- **Declared and captured are separate claims.** Generate the per-runtime surface (host event → canonical name, captured count, declared-only list) from the vocabulary plus real payloads. A mapping written from the runtime's own step registry reads exactly like a verified one in a table, and shipping it unlabelled is how "all events mapped" becomes a false statement.
- **Re-derive every number in a verification document from the artifact before writing it.** A test filename, suite count or fixture total recalled from memory is a claim the repo contradicts on first read; pull the file list, the suite summary line and the generated counts, then write them.
- **An observer producer attaches as its own hook entry, never merged into a fail-closed guard's entry.** The guard keeps deciding alone; the observer exits 0 unconditionally so it can never change a decision. Merging them makes the verdict depend on which of your scripts ran first.
- **Exactly-once across a crash needs destination-side identity, not ordered steps.** Appending to the sink and then moving the input to `processed/` leaves a window: a kill between them re-appends on restart. Read the identity set back out of the sink at the start of each drain and MOVE (never re-append) items already present; keep the raw item in `pending/` until the append is known-good, so a kill before it loses nothing. Make both windows deterministically testable with a crash-injection env var at named points rather than racing a real failure.
- **Directory existence is not installation.** A symlink that exists but does not resolve reads as installed to `ls` and as missing to the runtime; configured dirs that point at deleted paths fail silently in every runtime. Verify resolution explicitly and demand a behavioural probe before calling a surface present.
- **Runtimes without hooks are still in scope.** Observe them out-of-band (CLI wrapper, transcript tail, provider log) or show them as an explicit hole in the coverage matrix — never silently drop them from the plan.

## Plan gates for this class of work

- **Reuse check per component** before any custom build (step 3); "build custom, because nothing existing fits" is a required line, not an optional one.
- **Scope enumerated from reality** (step 2): the plan records the command whose output fixed the count.
- **Two verification classes:** per-runtime proof gates AND the cross-cutting integration pass from the gates list.
- **Task by task:** one task in progress at a time, no task starts before its predecessor's gate passes, and the publish/deploy task sits after the integration pass. When the owner wants plan review before implementation, send the plan plus its survey file to a second model (run it as a background process when it will exceed the foreground timeout) and fold the verdicts in before handing out coding work.

## Pitfalls

- Sizing the work to the runtimes you remember instead of the ones installed — the scope is a command output, not a memory, and subtasks must cover the full scope they claim.
- Replacing the original timestamp/bytes with the normalized value "to keep the log clean": the raw must survive, and a lossy record cannot be re-parsed when the canonicalizer changes.
- Putting a network call, model call, or DB write in a blocking pre-tool hook.
- Emitting from the model-facing path: the model keeps reading the original bytes; the normalized copy is a second representation, never the record the agent acts on.
- Treating a per-runtime unit test as proof the pipeline works end to end.
- Claiming an integration pass without naming what it reconciled — counts that match the source systems are the proof, not a green test file.
- **Exported environment variables leaking into the hooks the runtime fires.** A spool/sink path `export`ed in your shell is inherited by the runtime you launch, so every hook it fires writes to your scratch path and a canary happily certifies a temporary directory. Print both paths, record them in the evidence, and assert in the suite that the evidence came from the real spool.
- **Running the gate through a pipe.** `unittest ... | grep -E 'OK|FAILED'` reports the exit status of `grep`, so a red suite can look green; read the summary line itself or run the suite unpiped.
- **Assuming one runtime one producer dialect.** A runtime can emit the same moment twice through different dialects (a hook event and a legacy turn callback for one turn) with different key names and different canonical event names — both are legitimate signals, so neither may be dropped as a duplicate, but a rollup that counts turns double-counts unless the events carry a shared turn-level join key. Emit `turn_key = agent|session|turn` alongside the per-event dedupe key.

## Support files

- `references/agent-cli-hook-surfaces.md` — per-runtime hook config paths, event names, payload keys, blocking/async behavior, plugin + skills load locations, and the discovery surfaces (AGENTS.md rule, skill symlink, cross-host install) that make the other agents actually use the tool.
- `references/hook-pipeline-and-canary.md` — the producer/spool/drainer/sink recipe with the exactly-once and crash-injection patterns, the canary check list, the per-dialect identity + usage key table (session / turn / tool-call / tokens, Claude vs Codex vs Hermes), and the hook-wiring edit plus its one-command revert.
