# Provider verification & subscription-only fallback (field-tested 2026-08-24)

A single config-repair session surfaced four durable lessons. The YAML-parse
failure class is covered in SKILL.md Class 1; this reference holds the
provider-level detail.

## Lesson 1 — verify each provider/model with a real call, not status

`hermes doctor` saying "logged in" and `hermes auth list` showing a token in the
credential pool are NOT proof the provider generates. Balance, plan scope, and
OAuth token state all live upstream of the config.

Prove it with a one-shot generation call (exit 0 + literal `OK`):
```bash
H=~/.hermes/hermes-agent/venv/bin/hermes; [ -x "$H" ] || H=hermes
"$H" chat -q 'Reply with exactly OK' --provider <provider> -m <model> -Q 2>&1 | tail -4
```

## Lesson 2 — credential state errors to expect (both non-config)

- **`openai-codex` → HTTP 401 `Could not find the appropriate key in your
  authentication token. Please try signing in again.`** (older builds:
  `Could not parse your authentication token`): the Hermes-side OAuth session is
  gone. `auth list` may show `device_code exhausted (N m left)`, but that
  cooldown is NOT the cause and waiting it out changes nothing —
  `hermes auth refresh openai-codex <id|label>` returns `the saved session is no
  longer valid` when the refresh token itself is dead. Fix: re-login with
  `hermes auth add openai-codex --type oauth` (device code), or `--browser` for
  the localhost:1455 PKCE flow. `hermes login --provider openai-codex` is the
  older spelling; prefer `auth add` because it also sets label/priority.
- **`openai-codex` → HTTP 400 `not entitled to <model>` or a 429 with a
  multi-week reset**: before believing any quota story, check WHICH ChatGPT
  account the new credential belongs to. Device-code approval silently inherits
  the browser's live account, so a free second account can approve and store a
  valid token for that account's zero entitlement. Use the claims decode in
  SKILL.md Class 7 (`chatgpt_account_id` + `chatgpt_plan_type` vs
  `~/.codex/auth.json`), remove the credential, and re-approve in a private
  window signed in as the account that holds the plan.
- **`copilot` → HTTP 403 `not authorized to use this Copilot feature`**: the
  GitHub Copilot token/model combo is outside the account's plan scope. Not a
  config fix; it needs a plan/model the account is entitled to.

Rule: if a fallback target does not generate, NEVER leave it configured as the
fallback on the strength of its status alone. A verified-dead fallback turns a
primary failure into a double failure.

## Lesson 3 — two separate fallback chains

- Top-level `fallback_providers:` = the MAIN-CHAT fallback (primary model's
  turn fails).
- Nested `auxiliary.<role>.fallback_providers:` = auxiliary task fallback
  (compression/vision/etc.). Independent of the main chain.

Confirm which the user means before editing, and use a surgical string replace
for list-valued keys — `hermes config set fallback_providers <yaml-list>` tends
to emit a quoted scalar, not a YAML list.

## Lesson 4 — Max's fallback policy: subscription first, DeepSeek as the paid-last-resort

Default posture: fallback providers should be flat-subscription-backed
(`openai-codex`, `copilot`), not a metered pay-per-token API — so a quota blip
does not turn into an unbounded bill. Do not add a metered provider on your own
initiative.

Max's explicit exception (stated as "for broken tokens you can use deepseek
token to fall back"): when a token/key is dead or out of credit, DeepSeek flash
is an approved fallback because it is cheap and separately topped up. In that
case DeepSeek goes **first** in the chain (a broken primary should land on the
cheap survivor, not on another subscription that may share the same outage) and
the existing subscription entries stay after it — append, never replace.
Re-check the DeepSeek balance before claiming the fallback is usable; a $0
balance makes the whole chain decorative.

## Lesson 5 — a provider rotation is a per-lane sweep, not one global list

`auxiliary.<role>.fallback_providers` does NOT inherit the top-level chain. Each
lane (vision, web_extract, compression, skills_hub, approval, mcp,
title_generation, goal_judge, curator, monitor, session_search, flush_memories,
triage, kanban) carries its own `provider`/`model` and fails on its own the
moment that provider is out of credit or retired. That failure is quiet: the
lane just returns nothing or retries once and gives up, so the user sees a
broken feature, not a provider error.

Sweep it programmatically, not by eye:

```bash
ruby -ryaml -e 'c=YAML.load_file(ARGV[0]); (c["auxiliary"]||{}).each{|k,v| next unless v.is_a?(Hash);
  fb=(v["fallback_providers"]||[]).map{|x| x["provider"]}.join(",");
  puts "%-16s %-12s -> %s" % [k, v["provider"], fb.empty? ? "NONE" : fb]}' ~/.hermes/config.yaml
```

Any lane whose provider is out of credit/model-retired and whose fallback list
is empty is a live defect. Insert the fallback block right after that lane's own
`model:` (or `timeout:`) line — lane blocks have no fixed key order, so anchor on
the key that is always present in that block, and confirm the anchor is unique
before replacing.

Two mechanical rules for the patch script:

- Validate with **stock macOS ruby**, not python: `ruby -ryaml -e
  'YAML.load_file(ARGV[0])'` needs no install, while system `python3` on Max's
  Mac has no `yaml` module.
- Write backup → edit → validate → **auto-restore from the backup on any
  validation failure**, then exit non-zero. An unparseable `config.yaml` silently
  downgrades the whole install to defaults (Class 1), so a "small fallback tweak"
  that breaks YAML takes every model pin with it.

Verify semantically, per lane, by dumping `provider -> fallback list` after the
write and reading the table — never by re-reading the diff, which cannot show
that an anchor matched the wrong block.

## Safe config-edit recipe (no data loss)

1. `cp config.yaml config.yaml.bak-$(date +%Y%m%d-%H%M%S)`
2. Python string-replace of ONLY the target block — never `yaml.safe_dump` the
   whole file (it strips comments and reformats: observed 21 comment lines lost,
   828 → 806 lines).
3. Validate with the Hermes venv python (system python3 may lack yaml):
   `~/.hermes/hermes-agent/venv/bin/python -c "import yaml,yaml.safe_load(open('config.yaml'));print('YAML OK')"`
4. Confirm comment count preserved: `grep -c '^ *#' config.yaml` before == after.
5. Smoke-test generation on the edited provider/model.
