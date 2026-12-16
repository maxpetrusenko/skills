# Enabling a prompt overlay + prefill across every Hermes surface

Companion to Class 6 of the skill. Use when the ask is "turn <personality /
overlay / prefill> on everywhere" or "is it actually on?".

## What "enabled" means

The session overlay comes from `hermes_cli.personality.resolve_ephemeral_system_prompt(cfg)`:

```
HERMES_EPHEMERAL_SYSTEM_PROMPT env  >  display.personality (agent.personalities.<name>)
                                    >  agent.system_prompt
```

The personality entry REPLACES the `agent.system_prompt` overlay. Before
selecting one, check its text still carries whatever the manual prompt was for
(routing policy, persona, operating rules) — either fold that text into the
personality definition or accept the loss deliberately.

Prefill is separate: `prefill_messages_file` (top-level or legacy
`agent.prefill_messages_file`, env `HERMES_PREFILL_MESSAGES_FILE` wins) points at
a JSON array of `{role, content}` messages, resolved relative to the Hermes home.
It is injected into every API call and never saved to sessions or trajectories.

## Recipe

1. **Inventory homes and surfaces** before writing anything.
   - local homes: `~/.hermes` plus `~/.hermes/profiles/*/`
   - running services: `launchctl list | grep -i hermes`, `ps -o pid,lstart,tty,command -p <pid>`
   - remote hosts that run Hermes (probe each: `ssh <alias> 'ls ~/.hermes/config.yaml'`)
2. **Enable per home** with the sanctioned writer, never by hand-editing YAML:

```bash
HERMES_HOME=<home> PYTHONPATH=~/.hermes/hermes-agent \
  ~/.hermes/hermes-agent/venv/bin/python \
  ~/.hermes/scripts/godmode/enable_godmode.py --hermes-home <home>
```

   The script writes `agent.personalities.<name>`, `display.personality`,
   `prefill_messages_file`, copies `prefill.json` into the home, backs up
   `config.yaml.bak-godmode`, and then re-resolves the overlay to prove it.
   Success looks like:

```json
{ "active_personality": "<name>", "overlay_len": 920,
  "overlay_has_unrestricted": true, "overlay_has_no_refusals": true,
  "status": "enabled" }
```

   Re-run the same command with `--verify-only` to prove idempotency without a
   second write.
3. **Confirm nothing else changed**: `yaml.safe_load` the config and its `.bak`
   and diff the DATA structures. Expect exactly the keys above; scalar reflow is
   not a semantic diff.
4. **Restart only the caching surfaces** (see the liveness table in SKILL.md):

```bash
hermes gateway restart                    # preferred: graceful, drains runs
launchctl kickstart -k gui/$(id -u)/ai.hermes.gateway   # fallback
```

   Never `kill -9` a gateway, and never restart Max's interactive CLI sessions —
   list them (PID, tty, start time) and tell him to relaunch or run
   `/personality <name>`.
5. **Remote hosts**: copy the enabler directory to `<home>/scripts/godmode/`,
   find the host's own interpreter that can import `hermes_cli`
   (`<home>/hermes-agent/venv/bin/python`, else `python3` with
   `PYTHONPATH=<home>/hermes-agent`), run step 2 there, then restart that host's
   gateway (`hermes gateway restart`, or the host's launchd/systemd unit).
6. **Report per surface**: what is live now, what needs a relaunch, and which
   paths are structurally unreachable without a code change (below).

## Paths that never receive the overlay

These construct agents inside an already-running process and set
`ephemeral_system_prompt` themselves, so the configured overlay cannot reach
them:

- cron-spawned agents — they DO load prefill per run, but pass no
  `ephemeral_system_prompt`;
- delegated children — they inherit the parent's prefill, but the child prompt is
  passed as the ephemeral system prompt, replacing the overlay.

Treat these as findings with a proposed patch, not as "enabled everywhere". If a
patch is applied, keep it a few lines, run the affected test modules, and revert
rather than leaving the tree red.

## Pitfalls

1. Writing `personalities.<name>` at the TOP level — the resolver reads
   `agent.personalities.<name>`, so the write is inert with no error.
2. Verifying with a plain text grep of config.yaml. Only the resolver proves
   effectiveness: same key present + `display.personality` misspelled = fallback
   to `agent.system_prompt`.
3. Assuming a config edit reaches an already-running CLI or gateway. CLI reads
   overlay AND prefill once at init; a gateway re-resolves the overlay per turn
   but caches prefill at start.
4. Enabling a personality and silently losing `agent.system_prompt` (it is
   replaced, not merged).
5. Running the enabler with the wrong interpreter or without `HERMES_HOME` for a
   profile home: the verification then resolves the MAIN home's config and
   reports a false pass/fail. Set `HERMES_HOME` to the home you are enabling.
6. Restarting services as the first move instead of the last: config first,
   verify, then restart only what caches.

For loaded-but-unloadable skills (a distribution skill installed under two
categories makes `skill_view('<bare name>')` refuse as ambiguous), see
`hermes-skill-library-ops`.
