# Multi-stack model routing (Hermes + GBrain + repo scripts)

Companion depth for Class 4 and Class 5 in SKILL.md. Use when a provider changes
its model lineup, or when a model must be routed into a stack that is NOT Hermes
(a knowledge brain, a service, a cron script that POSTs to a provider API).

## Surface inventory — sweep all of these, not the one you were asked about

| Surface | Where | Key | Notes |
| --- | --- | --- | --- |
| Hermes agent default | `~/.hermes/config.yaml` | `model.default` / `model.provider` | `hermes config set model.default <id>` |
| Hermes subagents | same | `delegation.model` / `delegation.provider` | children inherit unless pinned |
| Hermes aux roles | same | `auxiliary.vision.model`, `.web_extract`, `.compression`, … | each pairs provider+model and rots independently |
| Hermes cron fleet | same | `cron.model` | unpinned jobs keep their own `model_snapshot`; move one with `hermes cron edit <id> --model <m>` |
| Hermes profiles | `~/.hermes/profiles/<p>/config.yaml` | `model.default` | per-profile; leave alone unless asked |
| Brain stack chat tiers | tool config (DB plane) | `models.tier.<tier>` | utility / reasoning / deep / subagent |
| Brain stack per-task | same | `models.chat`, `models.think`, `models.dream.synthesize`, `facts.extraction_model`, … | fall back to a tier |
| Repo / service scripts | the repo | the request body's `model` field | grep the provider name + `"model"` across `*.sh`, `*.py`, `*.mjs` |

## GBrain specifics

- `models.default` is a global hammer that OVERRIDES every per-tier key. Detect
  it by writing a tier and re-reading the routing table: if the row still shows
  the default's value with source `config: models.default`, the hammer won. Unset
  it (`gbrain config unset models.default`) and set tiers individually.
- The subagent tier wants a prompt-caching provider. gbrain warns
  `[models] tier.subagent resolved to "X" via "models.default" — provider does not
  support prompt caching. The loop will run hot`. Keep a caching-friendly model
  there unless the operator asks otherwise, and say why you left it.
- Provider keys: the file plane (`~/.gbrain/config.json`) folds ONLY
  `openai_api_key` / `anthropic_api_key` / `zeroentropy_api_key` into the gateway
  env. Any other provider's key must be in the PROCESS env of whatever runs the
  tool — a bare login shell fails where Hermes cron works.
- Provenance of a model string: the footer of `gbrain think "<q>"` reads
  `Model: <provider>:<model>`, and `gbrain models` prints the routing table.
  `gbrain models doctor` on 0.42.x reprints that same table and probes NOTHING
  (its own tip text claims otherwise) — never cite it as reachability evidence.

## dream / scheduled maintenance no-ops

- Filesystem phases (lint, backlinks, sync, synthesize, extract, patterns) skip
  with `requires a local brain directory; this brain has no on-disk checkout`
  unless `gbrain dream --dir <path>` is passed. A job without `--dir` looks
  healthy and does none of them.
- `--dir` must match the path the tool has REGISTERED as that source, not the
  path you assume is the brain. Read `gbrain sources status --json` (or
  `sources list --json`) first. Pairing `--dir <treeA>` with a source rooted at
  tree B scopes filesystem work to the wrong data and stamps freshness that lies.
- Symptom set of a source pointing at the wrong tree: nearly every page reported
  as an orphan, 0 facts reconciled, 0 take proposals, the calibration holder is
  the tool's own default identity, and half the cycle "skipped". Report it as one
  misconfiguration, not five bugs.
- Prove a fix with a bounded dry run and read the per-phase status, not the exit
  code:
  ```bash
  gbrain dream --dir <path> --phase lint --dry-run --json   # then read status/summary
  ```
  Enabling writes to someone's data is an operator decision — record the
  diagnosis and the exact commands instead of taking it unasked.

## Proving key/env wiring without printing secrets

Compare fingerprints against the record the agent itself uses — `~/.hermes/auth.json`
→ `credential_pool.<provider>[0].secret_fingerprint`:

```bash
zsh -c 'printf %s "$API_KEY" | shasum -a 256' | cut -c1-16   # must match the fingerprint prefix
env -i HOME="$HOME" /bin/zsh -c 'printenv API_KEY >/dev/null && echo present'  # loader, not GUI env
```

The stripped-environment check matters: the key may already be present via
`launchctl setenv` in the GUI session, which proves nothing about cron, ssh, or a
script that is launched without that session.

## Loader pattern for provider keys in shells

- One script owns the parse (`~/.hermes/scripts/load-<provider>-key.sh`): read the
  value from `~/.hermes/.env` at load time, export only when unset so an explicit
  override wins, and never store the literal in a dotfile.
- Source it from the file EVERY shell reads — for zsh that is `~/.zshenv` (login,
  interactive and script invocations), not `~/.zshrc`.
- Test it with a stripped environment, then confirm the app path works end to end
  (e.g. a real `gbrain think` from a bare login shell).

## Reporting the sweep

Record surfaces + values + revert commands in the human-readable model registry
(e.g. `manager/brain/shared/ops/model-registry.md`), and put user-visible
consequences (empty drafts, no replies, skipped maintenance) next to the rule so
the next reader knows what actually breaks.
