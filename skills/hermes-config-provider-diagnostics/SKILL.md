---
name: hermes-config-provider-diagnostics
description: Diagnose silent Hermes config decay and provider mismatches.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, config, troubleshooting, provider, diagnostics, yaml]
    related_skills: [hermes-agent]
---

# Hermes Config & Provider Diagnostics

## Overview

Several failure classes produce loud, confusing symptoms that all trace back to a
silent config problem — plus one class that produces NO symptom at all (a job
that exits 0 having skipped the work). They surface on Max's fleet and MASK a
root cause that is not where the error appears. Load this when:

- `hermes config set` fails, behaves oddly, or rejects the whole config file
- cron jobs fire with `Cron job '<name>' has no model configured`
- auxiliary roles (vision/compression/approval/title_generation) act as if
  never configured
- a chat turn dies with a provider HTTP 400 on the FIRST prompt of a session
- a provider's error message mentions a field Hermes shouldn't be sending
  (e.g. `session_id`), or a `provider=` label disagrees with the `base_url=`
- a subscription provider (Codex/Copilot) reports "logged in" or was just
  re-authenticated, yet every turn still lands on the fallback provider

For core CLI/config command reference, load `hermes-agent` first; this skill is
the diagnostic layer for "config is wrong but the error is far away."

## Class 1: config.yaml YAML parse failure silently disables every override

**The signature string** — `Falling back to default config — every user
override (auxiliary providers, fallback chain, model settings) is being
IGNORED`. When config.yaml won't parse, Hermes runs on defaults with no
error surfaced to the user. Everything downstream looks broken for unrelated
reasons.

**Downstream symptoms that mask it:**
- `hermes config set KEY VAL` fails or rejects the whole file
- Cron: `has no model configured (job.model=None, HERMES_MODEL='', config.yaml
  model.default missing or empty)` — model.default reads empty because the
  file fell back to defaults
- Auxiliary roles behave as if never set
- `patch`/`write_file` refuse to edit `~/.hermes/config.yaml`
  ("Refusing to write to Hermes config file ... Agent cannot modify
  security-sensitive configuration") — terminal is the right editor

**Find it:**
```bash
# Hermes venv python has yaml; system python3 may NOT.
~/.hermes/hermes-agent/venv/bin/python -c "import yaml; yaml.safe_load(open('config.yaml')); print('YAML OK')"
```
Common shape: a block sequence pasted/merged at the wrong indent, where a list
re-nests itself at deeper indentation than its siblings (seen in
`protected_addresses:`). The `hermes --version` invocation itself reports the
parse error with a line/column, e.g.:
`Failed to parse ... line 363, column 3: did not find expected key`.
A second recurring signature is a list block DUPLICATED lower in the same file
(the same entries appearing twice), so scan for repeats when the first pass
doesn't find an obvious indent error. This corruption class RECURS on the fleet —
re-validate YAML before debugging any downstream symptom, and note that a failed
`hermes --version` means a fresh `hermes` process here runs on defaults.

**Fix (terminal, not write_file):**
1. `cp config.yaml config.yaml.bak-$(date +%Y%m%d-%H%M%S)`
2. Locate the block: the first column-key whose indented children include a
   list re-listing itself deeper.
3. Rewrite ONLY that block with uniform 4-space indent (or unindent to the
   parent key's level). Preserve every REAL entry — but DROP junk entries that
   leaked in from OTHER keys. Signature (2026-09-04, `protected_addresses`): the
   list held `"0 inactive. - Strict V1 lane"` (a lane-config value), `"2 GiB. -
   Google Drive"` (a context/memory limit), and `"212 main street"` mixed among 15
   genuine addresses. Those are corruption, not data — "never drop data" does NOT
   mean keep them. Identify the genuine entries by diffing a clean older `.bak`
   and keep only values of that field's actual type.
4. Re-validate with the venv-python yaml check above.
5. Re-apply intended config via `hermes config set ...`, then prove it with a
   real call: `hermes chat -q 'Reply with exactly OK' -m <model> --provider <p> -Q`.

See `references/hermes-config-yaml-corruption-and-provider-base-url-mismatch.md`
for the 2026-08-22 worked case.

## Class 2: provider label vs base_url routing mismatch → provider rejects Hermes' own field

**Signature:** a 400 from a provider that complains about a Hermes-internal
field, e.g. `Invalid value at 'session_id' (TYPE_INT64), "<hermes-session-id>"`.
The logged turn shows a `provider=` label that disagrees with the `base_url=`.

**Mechanism:** Hermes injects a `session_id` body field on the OpenAI-wire path
for openrouter/nous attribution. If the `provider=` label is `openrouter` but
`base_url=` points at an endpoint that validates that field (Gemini's
OpenAI-compat schema expects `session_id` as INT64), the provider rejects the
string Hermes session id.

**The image-gen leak:** `OPENROUTER_BASE_URL` pointed at
`https://generativelanguage.googleapis.com/v1beta/openai/` is an image-gen trick
(so `gemini-2.5-flash-image` runs through the openrouter image plugin). That
env var is GLOBAL — `image_gen.openrouter.surface=images` scopes the image rail,
but the base_url leaks to the CHAT-completions surface. Any chat model routed
via `provider=openrouter` then hits Gemini.

**Key facts:**
- The 400 is non-retryable (BadRequestError → "Non-retryable client error"), so
  the very first turn of a session dies.
- It FIXES ITSELF when the chat model moves to a native provider
  (`provider=deepseek`, `base_url=''`), which is why it LOOKS like a
  first-prompt-only bug.

**Diagnostic gut check:** before assuming a 400 is Hermes' fault, read the
logged `provider=` and `base_url=` together. Openrouter label + Google base_url
= config mismatch, not a Hermes bug.

**Guardrail:** keep chat models on native providers; reserve the `provider=
openrouter` + Gemini base_url hack strictly for image generation; if a chat
model must use openrouter, restore the real OpenRouter base_url.

## Class 3: delegation route points at a dead provider → every subagent fails in seconds

**Signature:** an entire `delegate_task` fan-out dies almost instantly (a few
seconds, not minutes), every child in the batch fails with the SAME
harness-level error, and the error text blames the child's own output shape —
e.g. "Final answer does not satisfy the declared output_schema (after 1 retry)".
The schema is not the problem. The child never got a model response.

A second, louder signature is a batch notice where every task shows `api_calls=1`
and a 2-5 second duration, with the provider's own billing/quota text quoted
verbatim in the error (e.g. `You have no credits remaining. Add credits to
continue using the API`). When the provider names its own quota or key, that IS
the cause — nothing about the brief, schema, or task is in play.

**Mechanism:** the child harness reports only that it could not produce a valid
final answer. The upstream cause (provider out of credit, revoked key, wrong
provider label) is swallowed into the child's transcript, so the visible error
points at the output schema and the instinctive fix — relax the schema or
rewrite the brief — cannot possibly work.

**Find it:** read the batch completion notice FIRST — it carries, per task,
`Model:`, `status`, `api_calls`, duration and the raw error. Two tells are
decisive on their own:
- every task names the SAME unexpected model (a route pinned somewhere, not the
  model you believed delegation was using);
- `api_calls=1` plus a few seconds of runtime for every task (the children never
  reached a model at all).

Only then read a child transcript for the mechanism. They live under
`~/.hermes/cache/delegation/live/<delegation_id>/task-N.log` and the real cause
is on the last `final |` line:

```bash
cd ~/.hermes/cache/delegation/live/<delegation_id>
for f in task-*.log; do echo "=== $f ==="; grep -E 'final \||error|credits|unauthor' "$f" | tail -3; done
hermes config get delegation.provider
hermes config get delegation.model
```

A uniform fast failure across every child in a batch is the tell. One child
failing slowly is a task problem; all of them failing in seconds is a route
problem.

**Fix:**
1. Confirm the route and repoint it with the config CLI (file editors refuse
   the Hermes config by design):
   `hermes config set delegation.provider <provider>`
   `hermes config set delegation.model <model>`
   Do not trust the model list alone and do not guess an id. `GET /v1/models` can
   omit ids the endpoint still accepts, while some listed-looking ids are rejected.
   Probe each candidate with a 1-token completion and read which ones succeed;
   a rejected id returns the provider's canonical list in the error body, which is
   the authoritative naming:
   ```bash
   for m in <candidate-a> <candidate-b>; do
     curl -s -o /tmp/probe.json -w "$m %{http_code}\n" <base_url>/chat/completions \
       -H "Authorization: Bearer $<PROVIDER>_API_KEY" -H 'Content-Type: application/json' \
       -d "{\"model\":\"$m\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}"
     python3 -c "import json;print((json.load(open('/tmp/probe.json')).get('error') or {}).get('message','OK')[:80])"
   done
   ```
   Set the discovered canonical id as the pin, then re-prove with a real child.
2. Sweep for OTHER sections pointing at the same dead route — `auxiliary.vision`,
   `auxiliary.compression`, `auxiliary.web_extract` all carry their own
   `provider`/`model` pair and rot independently. A fixed delegation route with a
   still-dead vision route is a half-fix; say so instead of reporting the outage
   as handled.
3. Prove it with a real fan-out, not a config readback. Two bounded tasks, one of
   which writes a file, then read that file back yourself and re-run anything the
   child claimed to test. A config readback proves the value changed; only a
   completed child with a verified side effect proves the route works.

**Key facts:**
- The running session picks up `hermes config set` changes immediately; no
  relaunch was needed for the delegation route. Do not assume a relaunch is
  required, and do not claim one was. This holds for ROUTE/PROVIDER keys only —
  session overlay and prefill are read once at process init (Class 6), so a route
  change and an overlay change have opposite liveness.
- Take a timestamped `.bak` of config.yaml before any edit made by hand; the CLI
  path does not need one.
- If a child reports failure or timeout but its artifacts are complete on disk,
  the report is a false negative — a child can time out while composing its
  summary after finishing all its writes. Check the artifact before rebuilding.
- After a fast batch failure, enumerate the batch's intended artifact set and
  check which items ACTUALLY landed on disk before re-dispatching. A lane can die
  having finished a fraction of its list (one file of thirteen), and a blind
  re-dispatch both redoes finished work and can collide with the partial output.
  Read the child transcript's last commands to see how far it got, and finish the
  remainder yourself when it is mechanical.

For the FALLBACK-CHAIN work specifically — the two independent chains (top-level
vs `auxiliary.<role>`), the per-lane sweep with `ruby -ryaml`, the write-backup-validate-auto-restore
recipe, and Max's fallback policy (subscription first; DeepSeek flash first-in-chain
only when a token is dead) — see
`references/provider-verification-and-subscription-fallback.md`. A lane whose provider
is out of credit and whose fallback list is empty is a live defect even though nothing
errors; sweep every lane, not just the one that broke.

## Class 4: provider renamed/retired a model → the stale pin is one of MANY surfaces

**Signature:** a provider ships a new generation and users keep naming the old
string, or a "which model am I on?" question reveals the running model is an
ALIAS whose target changed underneath it. Nothing errors, so nothing prompts a
sweep — the fleet silently splits across generations.

**Mechanism:** model strings are pinned in at least six independent places, and
the provider's compatibility aliases hide the drift. A config that names a
retired model still returns 200 while the provider serves something else
entirely, so read the RESPONSE `model` field, never the request field, to learn
what actually ran. Ask the provider which ids exist instead of trusting memory:

```bash
# canonical list — the error body also names them
curl -s $BASE/models -H "Authorization: Bearer $KEY" | python3 -c "import sys,json;print([m['id'] for m in json.load(sys.stdin).get('data',[])])"
# per-name liveness + what it really resolves to
for m in <candidate> <legacy-alias>; do
  curl -s $BASE/chat/completions -H "Authorization: Bearer $KEY" -H 'Content-Type: application/json' \
    -d "{\"model\":\"$m\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":1}" \
  | python3 -c "import sys,json;d=json.load(sys.stdin);print('$m',d.get('model') or (d.get('error') or {}).get('message','')[:80])"
done
```

**Sweep every surface, not just the one that was asked about:**
`model.default`, `delegation.model`, every `auxiliary.*` role (vision, web_extract,
compression rot independently), `cron.model`, each `~/.hermes/profiles/*/config.yaml`,
then OUTSIDE Hermes: other agent stacks (gbrain tiers — `models.tier.*`, and don't
leave `models.default` set, it overrides the tiers), and any repo script that calls
a provider's HTTP API directly with a hardcoded model name. A repo sweep (`grep -rn
'"model"' --include='*.sh' --include='*.py'`) finds those; they are the ones nobody
remembers when a model retires.

**Key facts:**
- An alias returning 200 is not evidence it will keep working; check the
  response's `model` field and the provider changelog for retirement dates.
- When a whole generation folds into one model (multimodal + text in one id),
  delete the special-purpose pins rather than repointing them.
- Third-party stacks can only take provider keys the stack knows how to read
  (e.g. GBrain's file plane folds only openai/anthropic/zeroentropy). If the new
  provider's key has no file-plane field, the key must live in the PROCESS env of
  whatever runs the stack — a bare login shell will fail where Hermes cron works.
- Record the sweep in the human-readable model registry, with revert commands.

Depth for routing a model into stacks OUTSIDE Hermes — GBrain tiers, dream/
maintenance no-ops, provider keys that have no file-plane field, the shell
loader pattern, and proving wiring by fingerprint: see
`references/multi-stack-model-routing.md`.

## Class 5: a scheduled job exits 0 and did nothing

**Signature:** the job's history shows `last_status: error` with an opaque
message from a wrapper binary, OR — worse — no error at all while its output
lists most phases/items as skipped. Both shapes read as "the job runs".

**Mechanism:** two independent causes, and the loud one usually is not the real
one. (a) A scheduler whose working directory or interpreter shim is broken dies
before doing anything, and the wrapper's error names a path with no explanation.
(b) The tool itself skips work when the config does not line up — e.g. gbrain
skips every filesystem phase with "requires a local brain directory; this brain
has no on-disk checkout" when no checkout dir is passed, and still exits 0.
Fixing (a) alone leaves (b) in place, and the job keeps "succeeding" at nothing.

**Find it:**
1. Resolve the entrypoint shim by hand and check the target is readable. If it
   resolves and runs, the failure is environmental or already gone — then go
   looking for cause (b) instead of guessing.
2. Run the job's own command with a dry-run/bounded flag and read PER-ITEM status
   out of the structured output, never the exit code:
   ```bash
   <tool> <same args> --dry-run --json | python3 -c "import sys,json;d=json.load(sys.stdin);[print(p.get('phase'),p.get('status'),(p.get('summary') or '')[:80]) for p in d.get('phases',[])]"
   ```
   Every "skipped … requires X" line is work the job has never once done.
3. Before "fixing" it by supplying the missing input, confirm the input matches
   what the tool has registered: a dir passed for source A while the registered
   source points at tree B scopes the work to the wrong data and stamps
   freshness that lies. Check the registry (`<tool> sources status --json`) first.

**Fix:**
- Add a PREFLIGHT to the scheduled script: resolve the binary (`command -v` plus
  `realpath`), prove the target is readable, print `tool=<shim> real=<target>`,
  and exit 127/126 with the path or PATH named. A bare `EPERM reading "…"` from a
  wrapper costs an investigation; a named path ends it.
- Make the missing input explicit and overridable (`${TOOL_DIR:-<default>}`), and
  if the path is absent fall back to the previous invocation instead of failing
  the whole run — but log the fallback loudly so the skip is visible.
- Align the input with the tool's own registry before enabling writes, then prove
  it with a bounded dry run (`--phase <one> --dry-run`) and read the per-item
  status.
- Do not enable a write-capable maintenance job on someone's data when the
  registry mismatch is unresolved; record the diagnosis and let the operator
  decide (it changes what their data contains).

## Class 6: a config value is set but inert in the running session

**Signature:** "is <setting> enabled?" — `hermes config get <key>` returns the
intended value, or the key is plainly present in config.yaml, yet the session
acts as if it were unset (the persona/overlay/prefill never reaches the model).
The value is real; the process never loaded it.

**Mechanism:** config is not uniformly re-read per turn. The CLI resolves the
session overlay and loads the prefill file ONCE at process init (the ephemeral
system prompt and `prefill_messages` are passed to the agent constructor at
setup), so a long-lived `hermes` process keeps serving the values from ITS start
time regardless of what the file says now. Every session that process later
opens inherits the stale behavior. Route/provider keys behave the opposite way.

**Procedure:**

1. Resolve the EFFECTIVE value the way the CLI does — never the raw key alone:
   ```bash
   ~/.hermes/hermes-agent/venv/bin/python - <<'PY'
   from hermes_cli import config as C
   from hermes_cli.personality import resolve_ephemeral_system_prompt, active_personality_name
   cfg = C.read_raw_config()
   print('personality:', active_personality_name(cfg) or 'none')
   print('overlay:', resolve_ephemeral_system_prompt(cfg)[:200])
   PY
   ```
   Use the venv python: system python3 on Max's Mac has no `yaml` module.
2. Know the overlay precedence: `HERMES_EPHEMERAL_SYSTEM_PROMPT` env >
   `display.personality` name > `agent.system_prompt`. A selected personality
   REPLACES the `agent.system_prompt` overlay rather than adding to it, so
   enabling one silently drops the manual prompt — check the personality text
   still carries whatever the manual prompt was for.
3. Attribute the live session to its process, then compare timestamps:
   ```bash
   cat ~/.hermes/terminal-sessions/tty-dev-ttysNNN   # {"session_id": ..., "cwd": ...}
   ps -o pid,lstart,tty -p <pid>                     # the process's start time
   stat -f "%Sm %N" -t "%Y-%m-%d %H:%M:%S" ~/.hermes/config.yaml ~/.hermes/prefill.json
   ```
   Config file (or prefill file) written AFTER the process started => that
   process is running the old values. `ps -o tty` maps the tty in the
   terminal-sessions filename to the PID.
4. Do NOT try to prove it from state.db. `system_prompts` stores only the BUILT
   prompt (the ephemeral overlay is appended at API-call time and is never
   saved) and `sessions.system_prompt` is NULL, so the overlay string being
   absent there is not evidence either way. Process start time vs file mtime is
   the evidence.
5. Turn it on: `/personality <name>` applies the overlay immediately (sets the
   session prompt and forces agent re-init — no restart needed for the overlay
   itself); a NEW or CHANGED prefill file needs a fresh `hermes` process.

**Writing the setting (the enable side).** An overlay counts as enabled only when
the EFFECTIVE resolver returns it, so write the key the resolver actually reads
and then verify through the resolver itself:

- `display.personality` names an entry under `agent.personalities.<name>` —
  `available_personalities()` reads `_get(cfg, "agent", "personalities")`, so a
  personality written at TOP-LEVEL `personalities:` is silently ignored:
  `active_personality_name()` returns `''` and the overlay quietly falls back to
  `agent.system_prompt`. This is the most common way to "enable" something that
  never takes effect, and it produces no error anywhere.
- Edit with the repo's sanctioned writer — `utils.atomic_roundtrip_yaml_update(path,
  "<dotted.key>", value)`, run with the target home's venv python. A hand-rolled
  ruamel dump without the repo's settings (`YAML(typ="rt")`, `preserve_quotes`,
  `allow_unicode`, `indent(mapping=2, sequence=4, offset=2)`) reflows every
  wrapped scalar in the file and buries a three-line change in diff noise.
- Verify per home with `HERMES_HOME` pointed at that home, then call the target's
  OWN resolver (step 1): `HERMES_HOME=<home> <its venv python> -c "from hermes_cli
  import config as C; from hermes_cli.personality import
  resolve_ephemeral_system_prompt as r; print(r(C.read_raw_config())[:120])"`.
  Assert the resolved text carries the marker you enabled, not merely that the
  key is present. Re-run in verify-only mode to prove idempotency.
- Take a `.bak` next to each config before writing, and report the semantic diff
  (`yaml.safe_load` of new vs backup) rather than the textual diff, so scalar
  reflow is visibly not a semantic change.

**Liveness per surface** — one config write reaches different surfaces at
different times, so enable everywhere first, then restart exactly the surfaces
that cache:

| Surface | How it reads config | Action to take effect |
|---|---|---|
| CLI session | overlay + prefill once at process init | `/personality <name>` now, or relaunch `hermes` |
| Gateway | overlay per turn, prefill once at start | graceful `hermes gateway restart` |
| TUI gateway | per call | none |
| Cron run | prefill per run; no ephemeral overlay is passed at all | none for prefill; the overlay needs a code path fix |
| Delegate child | inherits prefill; the child prompt REPLACES the overlay | none for prefill; the overlay needs a code path fix |
| Profile home (`~/.hermes/profiles/<name>`) | its own config.yaml | enable per home |
| Remote host | its own Hermes home + gateway | enable per host, then restart that host's gateway |

A ready-made enabler for this class lives at
`~/.hermes/scripts/godmode/enable_godmode.py` — idempotent, comment-preserving,
self-verifying through the target's resolver, writes `config.yaml.bak-godmode`,
supports `--dry-run` and `--verify-only`. Generalise that script (it is
name-agnostic apart from its text file) instead of re-deriving the writes. Full
sweep recipe, per-host commands and expected verification output:
`references/prompt-overlay-and-prefill-enablement.md`.

**Key facts:**
- Report liveness per surface: "in config yes, in this session no — restart or
  `/personality <name>`" is the honest shape. Never answer an "is it enabled?"
  question from the config file alone when the file was written after the
  process started.
- An "enable it everywhere" ask is a SWEEP, not one config write: main home,
  every `profiles/*/config.yaml`, every remote host that runs Hermes, plus the
  surfaces above. Report per surface what is live now and what still needs a
  relaunch; never tell Max it is everywhere when running CLI processes predate
  the change.
- `~/.hermes/.hermes_history` is greppable for what was asked about a setting
  earlier, which is often the only record of when it was turned on.
- Config backups (`config.yaml.bak-*`, `.before-*`) with an `author`/key that
  predates the change are the cleanest way to date when a value was introduced.

## Class 7: subscription OAuth authenticates the WRONG account → silent fallback

**Signature:** a fresh `openai-codex` credential exists (`hermes auth list`
shows it, unexhausted), yet the primary never runs. The upstream errors that
prove it are two different messages with one cause:

- `Model entitlement rejection: this account is not entitled to <model> via
  openai-codex` — an HTTP 400 (BadRequestError), so it is not retried.
- `Codex provider quota exhausted (429); … retry after <N>s` where N is absurd
  (tens of days), or one model's 429 marking the WHOLE credential exhausted.

**Mechanism:** the device-code approval signs in whatever ChatGPT account the
browser was ALREADY holding. A second/free account approves happily, Hermes
stores a valid token, and that account cannot see the model the config names.
The 400/429 then gets recorded on the credential and Hermes falls through to
`fallback_providers` — so the user-visible symptom is "we are on DeepSeek",
never an auth error.

**Detect — prove the ACCOUNT, not the login.** Decode the stored token's claims
(`https://api.openai.com/auth` → `chatgpt_account_id`, `chatgpt_plan_type`) and
diff against the standalone CLI session that is known to work:
```bash
python3 - <<'PY'
import json,os,base64
def claims(t):
    p=t.split('.')[1]; p+='='*(-len(p)%4)
    return json.loads(base64.urlsafe_b64decode(p))
cx=json.load(open(os.path.expanduser("~/.codex/auth.json")))
h=json.load(open(os.path.expanduser("~/.hermes/auth.json")))["credential_pool"]["openai-codex"][0]
for n,t in [("codex-cli",cx["tokens"]["id_token"]),("hermes",h["access_token"])]:
    a=claims(t).get("https://api.openai.com/auth",{})
    print(n, a.get("chatgpt_account_id"), a.get("chatgpt_plan_type"))
print("codex-cli stored account_id:", cx["tokens"].get("account_id"))
PY
```
Different `chatgpt_account_id`, or `plan: free` where the working CLI says
`plus`, IS the bug — any quota number from that credential is fiction.

**Model entitlement is per account, but the advertised list is NOT the
entitlement list.** `gpt-6.1-sol` in a config inherited from another host may be
rejected by a free/wrong account (that is the 400 above), yet the same string
generates fine on the paid account. The endpoint is a discovery hint: models
routable through the subscription Responses path can be absent from it entirely.
Never conclude a model does not exist because `models` omits it, and never
downgrade a config pin on the strength of this list alone — probe instead:
```bash
curl -s "https://chatgpt.com/backend-api/codex/models?client_version=$(codex --version | awk '{print $2}')" \
  -H "Authorization: Bearer $TOK" -H 'User-Agent: codex-cli' \
  | python3 -c "import sys,json;[print(m.get('slug'),m.get('supported_in_api')) for m in json.load(sys.stdin).get('models',[])]"
```
`client_version` is a REQUIRED query param (its absence returns a 400 about a
missing field, not a model error). On Max's Mac this call needs the local vault
proxy disabled and an explicit CA file: `env -u HTTP_PROXY -u HTTPS_PROXY -u
http_proxy -u https_proxy SSL_CERT_FILE=/etc/ssl/cert.pem …`, otherwise it dies
407/SSL before reaching the endpoint.

**Fix:**
1. `hermes auth remove openai-codex <id>` for the wrong-account credential —
   removing the last one also suppresses the `device_code` source, which is fine;
   `hermes auth add` re-creates it.
2. `hermes auth add openai-codex --type oauth --label <name> --priority 0`, run in
   the background with `pty=true`, read the printed code, and put it on the
   clipboard for the user (`printf '<code>' | pbcopy`).
3. Open the verification URL in a PRIVATE browser window
   (`open -na "Google Chrome" --args --incognito <url>`) and tell the user
   exactly which email must approve. Skip this and the same wrong account
   approves again — the browser reuses its live session.
4. Re-run the claims decode BEFORE restoring config. Only a matching
   `chatgpt_account_id` + paid `plan` makes the login real.
5. Set the model with `hermes config set` (`patch`/`write_file` refuse
   `~/.hermes/config.yaml` by design) — scalar keys only; a dict-valued key such
   as `agent.reasoning_overrides` has no CLI support and needs a terminal YAML
   edit. Then prove it with a no-flag `hermes chat -q 'Reply with exactly OK' -Q`
   and read which model the log says served the turn — a green checkmark plus a
   fallback line is still a failure. A listed model that 400s on THIS account and
   an unlisted model that completes are both normal: the probe decides, not the list.

**Key facts:**
- `hermes auth refresh` takes ONE target (index, entry id, or exact label), never
  a bare provider with several entries. `Could not renew the OpenAI Codex
  sign-in … the saved session is no longer valid` means the refresh token is
dead: re-login, and do not wait for a cooldown that will never expire.
- `hermes auth status <provider>` printing `logged in` is about token presence.
  It says nothing about account identity, plan, model entitlement, or whether a
  turn can generate. Never report "connected" on it.
- Two dead-in-different-ways states look identical in `auth list`: a stale access
  token (refresh fixes) and a wrong account (only a fresh login fixes). The claims
  decode separates them in one call.
- Never copy `~/.codex/auth.json` tokens into `~/.hermes/auth.json` to "share" a
  subscription. Refresh tokens rotate — one client's refresh invalidates the
  other's session, which is how a working CLI and a dead Hermes pool coexist.

## Verification Checklist

- [ ] Confirmed whether the symptom is config-parse degradation (validate YAML
      with venv python first) vs a provider routing mismatch (read provider+base_url).
- [ ] Backed up config.yaml before editing.
- [ ] Edited via terminal (patch/write_file refuse Hermes config), preserved all data.
- [ ] Re-validated YAML, re-applied intended config, verified with a real
      `hermes chat` smoke test.
- [ ] Kept secrets out of any persisted note.
- [ ] For a fan-out that failed fast, read a child transcript before touching the
      brief or schema, and swept auxiliary routes for the same dead provider.
- [ ] For a model rename/retirement: swept all six Hermes surfaces PLUS outside
      stacks (gbrain tiers, repo scripts with hardcoded model strings), and
      proved the new route with a live call whose response names the model.
- [ ] Proved a provider change with a real call or a real fan-out whose side
      effect was read back, not with a config readback.
- [ ] Proved a key/env wiring by FINGERPRINT — the value's hash matches the
      credential record the agent itself uses — and never by printing the value.
- [ ] For a scheduled job: read per-item status from a bounded dry run, not the
      exit code, and left a preflight that names the resolved binary path.
- [ ] For "is <setting> enabled?": resolved the EFFECTIVE value (not the raw key),
      attributed the live session to its process, compared file mtime vs process
      start, and answered per surface instead of from the config file.
- [ ] For a subscription/OAuth provider: decoded `chatgpt_account_id` +
      `chatgpt_plan_type` from the stored token, PROBED the model with a direct
      request and matched `response.model` (absence from the advertised list is
      not proof it is unavailable), and proved a no-flag turn actually served
      by that provider (not a fallback line).
- [ ] For "enable it everywhere": wrote the key the resolver actually reads
      (`agent.personalities.<name>`, not top-level `personalities:`), verified per
      home via `HERMES_HOME` + the target's own resolver, restarted only the
      caching surfaces (gateway prefill), and listed the processes that still
      need a relaunch instead of claiming fleet-wide coverage.
