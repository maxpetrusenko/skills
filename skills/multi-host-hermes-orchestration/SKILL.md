---
name: multi-host-hermes-orchestration
description: Use when orchestrating Hermes across Max's main Mac and remote hosts like ssh mini/maxiclaw, keeping parent context clean while spawning remote Hermes workers with host-local permissions, gbrain, repo access, and gateway ownership discipline.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, orchestration, subagents, ssh, gbrain, gateway, telegram]
    related_skills: [hermes-agent, subagent-driven-development, hermes-agent-operations, brain-ops]
---

# Multi-Host Hermes Orchestration

## Overview

Use the main Hermes session as the control plane and remote Hermes installs as clean worker lanes. This keeps the parent context small while still using the permissions, files, sessions, gbrain state, gateways, and repo checkouts that live on other machines.

For Max's current setup, the default pattern is:

- Main MacBook Pro Hermes is the orchestrator/control plane: it receives CLI/Telegram intent and owns the final answer.
- Most execution/work should run on Mac mini by default unless Max explicitly says "my machine" or otherwise asks to run on the MacBook Pro.
- Remote mini/maxiclaw Hermes handles mini-local tasks through SSH one-shot sessions.
- Remote workers use their own permissions by default.
- If a task needs more permission than the remote already has, ask Max instead of copying secrets or broadening access silently.
- Durable facts go into manager references, skills, or memory; task progress goes into logs/reports.

## When to Use

Use this when the user asks to:

- run Hermes from the main machine while delegating subtasks to `ssh mini` / maxiclaw
- keep parent context clean through remote one-shot workers
- give a remote Hermes access to a repo, gbrain, or manager docs on that host
- decide where the Telegram gateway should run
- coordinate memory/gbrain between Hermes installs
- increase or validate delegation depth and orchestrator subagents

Do not use this for simple local-only questions. Use normal tools directly.

## References

- `references/2026-04-30-main-mini-cutover.md` captures the concrete session details for the main-Mac Telegram ownership cutover, mini SSH worker helper, delegation-depth config, manager updates, and pitfalls. Use it as an example after live inspection.
- `references/quiet-mini-x-and-fleet-watchdogs.md` captures the quiet reporting pattern for ssh-mini/X job watchdogs and Hermes fleet autoupdate audits: report only failures/not-working items plus useful self-improvement discoveries, not routine successful X jobs.
- `references/healthbuddy-shizhen-direct-mini-route.md` captures the field-tested Contabo→mini direct route for long-running HealthBuddy/ShizhenGPT image analysis: SSH reverse tunnel, Docker bridge listener, narrow firewall allow rule, Coolify env persistence, and verification commands.
- `references/ollama-runner-sleep-behind-proxy.md` captures the Mac mini Ollama sleep pattern: keep `ollama serve` available, set `OLLAMA_KEEP_ALIVE`, inject proxy `keep_alive`, and verify heavy runners with `ollama ps`.
- `references/contabo-matrix-hermes-bridge.md` captures the field-tested Contabo Synapse/Matrix setup for Hermes notifications to Element/iPhone: DNS-only Cloudflare record, Coolify Traefik labels, Synapse config, Matrix env keys, safe secret sync to Macs, and verification sends.
- `references/whatsapp-agent-number-mini.md` captures the current WhatsApp bot-number setup pattern: `+1 (954) 275-9666` paired on mini/maxiclaw as the separate Hermes WhatsApp account, with DM-first/mention-first rollout and gateway ownership boundaries.
- `references/matrix-login-and-registration-disabled.md` captures the Element login pitfall for private homeservers: public registration stays disabled; use Sign in with a pre-created account and verify via Matrix login API without printing tokens/passwords.
- `references/matrix-fleet-project-rooms-and-collaborator-access.md` captures the fleet Matrix pattern for per-host Hermes/OpenClaw bot accounts, project rooms, least-privilege collaborator access, bot auto-join, safe VPS SSH onboarding without emailing passwords, and the Matrix-first correction for agent ecosystems: avoid Slack/Discord/Matrix sprawl when Matrix is already running; verify actual bot membership and join every expected agent to the shared coordination room.
- `references/matrix-fleet-action-readiness.md` captures the follow-on readiness ladder for Matrix fleet agents: membership is not action readiness; verify gateway/runtime, mention policy, model auth, tool execution, and a visible proof-marker reply before claiming agents can act.
- `references/matrix-proof-of-life-provider-gating.md` captures the sharper proof-of-life pattern for Matrix fleet bots: use unique marker + harmless tool output, separate room/channel/mention/runtime/provider failures, and do local OpenClaw smoke tests before changing Matrix config when transport is healthy.
- `references/background-remote-worker-report-pattern.md` captures Max's preferred pattern for long investigations from Telegram: launch background remote Hermes workers with one complete prompt and report paths instead of blocking the parent chat with foreground tool-by-tool inspection.
- For ambient transcript/wearable ingestion into Contabo + Matrix, load `ambient-context-ingestion`. Its `references/bee-contabo-matrix-hello-world.md` captures the Bee hello-world proof pattern: local Bee stream, SSH to Contabo, sqlite insert/readback, then Matrix ack.

## Default Posture (current Max setup)

Default posture for new sessions:

- **MAIN (`main`, M4 mini, ssh `maxiclaw`)** is the always-on control plane AND a general agent worker — first choice for new durable sessions.
- **`workstation` (MacBook Pro)** is an interactive client/workstation, NOT the control plane. Unattended launches from it are unreliable (Doppler TLS currently fails), so launch unattended work on MAIN.
- **`uniclaw`** is a Max-owned second Mac mini agent worker (reachability state ≠ classification — treat it as an active worker as soon as it is back on the tailnet). Its remote login is a different account from its desktop session: `ssh uniclaw@uniclaw.local` lands in an admin shell while `stat -f%Su /dev/console` reports the GUI user, so GUI automation there needs a process inside the desktop session. See `macos-computer-use/references/remote-mac-control.md`.
- **`builder` VPS** is the Docker build / isolation worker. **`hosting` VPS** is production only — never general agent jobs.
- Main Hermes can wake on a schedule, SSH into workers, check health, and go quiet again. Healthy result: no report / `NO_REPORT`. Broken result: concise failure report or bounded repair if explicitly allowed.

The fleet inventory (canonical names, roles, capabilities, status, tailnet IPs) lives in
`manager/catalog/hosts.yml` and is the single source of truth. The System Map renders from
it (`manager/scripts/gen-system-map.py`). Do not hand-maintain a parallel machine list,
and do not rename hosts ad-hoc in prose — the names collide.

Preferred local command:

```bash
~/.hermes/scripts/hermes_mini_worker.sh "Reply with exactly MINI_OK"
```

Override remote working directory for repo-local work:

```bash
HERMES_MINI_WORKDIR=/Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com \
  ~/.hermes/scripts/hermes_mini_worker.sh "Check git status and summarize deployment risk."
```

The helper runs a one-shot remote Hermes session via SSH. It is better than stuffing remote command output into the parent context because the remote Hermes can inspect, reason, and summarize from its own context.

## Capability-based host routing

Route workers by capability (declared in `catalog/hosts.yml#hosts[*].capabilities`), never by hardcoded host name. Reading "uniclaw is offline" as "uniclaw is not a worker" — reachability is not classification. The split:

| host | capabilities | use it for |
| --- | --- | --- |
| `main` | interactive, claude, codex, hermes, gbrain, worker | always-on control host; first choice for new durable sessions; general agent work |
| `uniclaw` | worker, claude, codex, hermes, large-storage | second Mac mini agent worker (route work here as soon as it's back on the tailnet) |
| `builder` | worker, docker, build, isolated | Docker builds and sandboxed jobs — keep builds off the production box |
| `hosting` | production | production apps ONLY. Never general agent jobs. |
| `workstation` | interactive-client, claude, codex, hermes | interactive client; not always-on; Doppler TLS unreliable here |
| `phone` | control-client | control only — runs no agents |

Interactive subscription auth (Claude/Codex OAuth) is separate from unattended API auth
(Doppler); never collapse the two credential models.

## Cross-host session visibility (locator, never a second DB)

"It is open on the laptop — why can't the mini/phone see it?" A terminal-local process is
visible only to the host running it. The fix is a GENERATED read-only projection
(`manager/scripts/session-index.py` → `state/session-index.json`), NOT another database.
Attach and resume are different actions: a live tmux session is attached as the SAME
process (`tmux attach -t <name>`); a dead one is provider-native resumed
(`hermes --resume <id>` / `claude --resume <id>` / `codex resume <id>`). Never attach
twice to a live non-tmux Claude/Codex thread — two writers corrupt one transcript.

Liveness beyond tmux: also scan the process table per host
(`ps -axo pid=,etime=,command=`, filtered to the agent binaries). It is the only way to
answer "what is actually running" rather than "what was recently active", and it is the
only way to catch a Claude/Codex started outside tmux.

The full probe pattern, manager CLI semantics, and serving the JSON to a phone are in
`agent-session-introspection/references/cross-host-session-index.md`. Load that reference
before touching the index — the rules and pitfalls there carry.

## Direct SSH Pattern

Direct SSH pattern using the current mini alias:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 maxiclaw \
  'zsh -lc '\''cd ~/Desktop/Projects && hermes chat -q "TASK" -Q --toolsets terminal,file,skills,session_search,memory,web'\'''
```

If a runbook still says `mini`, probe both aliases before changing automation:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=8 maxiclaw 'printf %s "$HOME"'
ssh -o BatchMode=yes -o ConnectTimeout=8 mini 'printf %s "$HOME"'
```

Never rely on plain `ssh maxiclaw 'hermes ...'` unless PATH has just been verified.

## Prompt Contract for Remote Workers

Every remote worker prompt should include:

1. The exact host-local path or repo.
2. The goal.
3. Allowed mutations: read-only, edit files, commit, deploy, etc.
4. Permission boundary: use existing host permissions only; ask if more are needed.
5. Verification command or output handle.
6. Summary format.

Example:

```text
You are Hermes running on mini/maxiclaw. Work in /Users/maxsmacmini/Desktop/Projects/maxpetrusenko.com. Use your existing host permissions only. Do not copy secrets or request new access unless blocked. Goal: inspect why the Cloudflare Pages deploy failed. Allowed: read files and run build/test commands only. Not allowed: deploy or push. Return: root cause, commands run, file paths, and exact next action.
```

## Manager Agent Control Gate

The `manager/` repo (Max's private ops and agent-brain manager) ships a deterministic policy gate at `scripts/agent-control-gate` that any non-trivial ask touching fleet/prod/people/projects must pass. Default behavior when a session lands on such an ask: run the preflight gate first, plan work to satisfy the evidence it lists, and re-run with `--phase done` plus the matching evidence flags before claiming completion.

```bash
# Preflight (no execution, just classifies and lists required evidence)
cd ~/Desktop/Projects/manager && bash scripts/agent-control-gate --task "<the ask>"

# Done (after the work; same evidence gate, now mandatory)
cd ~/Desktop/Projects/manager && bash scripts/agent-control-gate --phase done --task "<the ask>" \
  --brain-lookup --docs-read --web-sources --source-links --written-plan \
  --subagent-review --test-plan --client-scope-checked --secret-scan \
  --verification --memory-decision --gbrain-sync --no-risky-action
```

Key behavior to keep in mind:

- **Preflight is the checklist, not a substitute for doing the work.** Tier 1 preflight-pass just tells you which evidence flags the eventual `done` call will require. The agent still has to gather them.
- **Tier scales with risk.** Most fleet ops are tier 1. Anything public-facing (sharing onboarding IPs, posting, paying, DNS, gateways, deploying) usually needs tier 2 or 3 and explicit `--approval`. Don't self-approve public-facing steps.
- **Skipping the gate is a real failure mode.** The first instinct on a one-off ask is "it's small, just do it." It's not small if it touches Contabo/VPS, partner machines, or "users" in the onboarding sense. The gate is what makes that judgment deterministic instead of vibes.
- **Read manager's `brain/` and `policies/` before deciding what the gate requires.** If a referenced project (e.g. "bitvault") does not appear in `manager/brain/`, `manager/catalog/`, `manager/projects/`, or `manager/docs/`, that absence is a finding — treat the ask as blocked until the user points to the right path. Do not invent or guess.
- **For tailnet/headscale/tailscale work on Contabo specifically, prefer the project's `coolify-deploy` and `coolify-app-status` scripts over hand-installed daemons.** See `references/tailnet-non-tech-onboarding.md` for the proven path.

See `references/manager-agent-control-gate.md` for the full evidence-flag taxonomy, tier escalation, and field-tested examples.

## Tailnet Onboarding (Family / Non-Technical Hosts)

When Max asks to add a computer he interacts with regularly — and especially a non-technical family member's machine — the right path is the tailnet, not raw SSH + port-forward. Two diagnostic questions up front:

1. Is the target IP actually a public IP, or behind CGNAT (carrier-grade NAT, very common on residential Russian / mobile lines)?
2. Is the host running something that accepts inbound connections (OpenSSH Server, Tailscale daemon)?

The CGNAT diagnostic is one ping: a public IP pings from a remote network. A CGNAT IP does not. If ping fails and the IP is in a residential range, stop trying to punch ports and pivot to a NAT-traversing overlay (Tailscale / headscale / Netbird / ZeroTier). The two-week debugging loop you save is worth more than the tool choice.

The standard non-tech onboarding script (Windows 10/11):

```
Шаг 1. Включи компьютер и не усыпляй его
Шаг 2. Открой https://tailscale.com/download/windows
Шаг 3. Скачай и установи Tailscale
Шаг 4. После установки откроется окно — войди через Google
Шаг 5. Появится окошко с надписью "Connected" и твой адрес
        вида 100.x.y.z — СКИНЬ МНЕ ЭТОТ АДРЕС
Шаг 6. Не закрывай Tailscale, пусть висит в трее
```

Once the family member sends back a `100.x.y.z`, install OpenSSH Server, Bitwarden, or whatever else Max needs from the agent side over that tunnel — no firewall dance, no port forwarding, works through CGNAT.

If the family member cannot install Tailscale (work PC, no admin rights), the fallback is a guided PowerShell block: Win+I → Apps → Optional features → Add a feature → OpenSSH Server → install, then `Start-Service sshd; Set-Service -Name sshd -StartupType Automatic; New-NetFirewallRule -Name sshd -DisplayName 'OpenSSH Server' -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22`. Then have them open https://ifconfig.me and send the IP. This still hits CGNAT and may not work — Tailscale is the better default.

For self-hosted control of the tailnet (Tailscale-free, Tailscale-cost-free at scale, owns user/namespace policy), use headscale on Contabo with a single systemd unit and the Coolify path. Don't hand-install daemons on Contabo when `manager/scripts/coolify-deploy` and `coolify-app-status` exist; the deploy script handles proxy labels, env, and rollback for free.

See `references/tailnet-non-tech-onboarding.md` for the CGNAT diagnostic details, headscale-vs-Tailscale decision matrix, Windows OpenSSH install transcript, and the "share server IPs with users for onboarding" public-facing approval ladder (this is a tier 2/3 gate, not "just send it").

## Permissions Rule

Remote Hermes should use its own permissions most of the time. Do not automatically transfer tokens from main to mini or mini to main.

Ask Max before:

- copying or moving bot tokens, API keys, OAuth tokens, SSH keys, browser profiles, or cookies
- granting a deploy key write access
- starting/stopping a public-facing gateway or webhook owner
- deploying, pushing, posting, messaging, paying, or changing production DNS
- giving a remote worker access to private folders outside the task scope

If the remote is blocked by missing access, return a crisp permission request: what permission, why, target host, and least-privilege option.

## Quiet Periodic Reporting

For recurring ssh-mini/X/fleet-monitoring jobs, Max wants exception-driven reports, not routine success summaries. The default is silence unless something broke, did not work, or represents a useful self-improvement discovery.

If Max asks about provider safety flags, ban risk, or "what triggered that" across machines, treat it as an active fleet audit: search local and remote `~/.hermes/logs/{errors,agent,gateway.error,gateway}.log` and `~/.hermes/sessions/request_dump*.json` for `cyber_policy`, `possible cybersecurity risk`, and `Trusted Access for Cyber`; extract the exact session IDs, prompts/tool calls, model/provider, timestamps, and cron job names; pause any recurring job that produced the flag before final reporting. See `references/provider-safety-flag-fleet-audit.md` for the field-tested pattern.

Use this pattern for quiet watchdogs:

1. Schedule the job with `deliver=local`, not Telegram/origin direct delivery.
2. Give the job the `messaging` toolset.
3. Have the prompt emit exactly `NO_REPORT` and avoid `send_message` when nothing is report-worthy.
4. On actionable failures or valuable discoveries, call `send_message(target="telegram", message=...)` and final-answer exactly `SENT`.
5. Treat routine successful X outreach/posts/replies as non-reportable. Report X only for broken browser/bird/auth/cookie/visibility/delivery conditions or useful learned workflow improvements.
6. For fleet autoupdate, do not report `Update available` alone if the daily updater schedule and latest success log are healthy. Report missing scripts, missing schedulers, stale/failed logs, unreachable hosts, or failed restarts.

See `references/quiet-mini-x-and-fleet-watchdogs.md` for the concrete mini probe and fleet updater watchdog pattern.

## Matrix Fleet Readiness

When Max asks whether agents joined channels and will reply/take action, verify the whole readiness ladder. Do not equate Matrix room membership with an operational agent.

Minimum proof before claiming an account can act:

1. Matrix membership in the intended room is verified.
2. The host has a running gateway/runtime for that Matrix account.
3. The Matrix channel reports connected/healthy.
4. Room allowlist and bot-to-bot policy allow the sender.
5. User allowlist/pairing allows the sender, especially `@max:...`; a Matrix gateway can be fully connected yet silently reject Max with `Unauthorized user` until `MATRIX_ALLOWED_USERS` or pairing approval is fixed.
6. Mention detection is satisfied in rooms.
7. The model/runtime can execute a tool.
8. The account posts a visible unique marker reply in the room.

For OpenClaw Matrix, install/configure the Matrix plugin explicitly and verify `openclaw channels status`. In bot-to-bot rooms prefer strict room allowlists, `allowBots: "mentions"`, and `groups.<roomId>.requireMention: true`. Be aware that OpenClaw may skip room messages with `no-mention` when a message only has Matrix `m.mentions` metadata but no visible mention/text pattern; inspect Matrix plugin logs before declaring the bot dead.

If OpenClaw transport is connected but no action reply appears, run a local OpenClaw smoke test before editing Matrix config again. Provider/auth/quota failures should be reported as “Matrix channel healthy; action blocked at model runtime,” not as channel failures. See `references/matrix-fleet-action-readiness.md` and `references/matrix-proof-of-life-provider-gating.md` for the proven checklist and proof-test pattern.

## Gateway / Telegram Ownership

The same Telegram bot token should not be actively owned by two Hermes gateways at once. Long-polling/webhook ownership can conflict.

Before concluding Telegram is down, separate four states: target discovery, Bot API transport, gateway receive loop, and active agent completion. A healthy `send_message`/Bot API test plus gateway log `inbound message` means Telegram transport works; if no final reply appears, inspect the active session and child processes for a slow/stalled tool run. Do not hard-restart the gateway as the first move, because that aborts hot Telegram work; send a concise diagnostic via the verified send path and ask/decide whether to clear the stuck job.

For cross-device notification bridges, split roles deliberately: an always-on VPS can host durable infrastructure such as Matrix/Synapse, while one Mac mini owns the Hermes gateway/WhatsApp receive path. Do not start a second Hermes gateway on the VPS just because the VPS hosts the server; only sync the runtime secrets that are needed, not every gateway token.

Cutover pattern:

1. Verify token presence on target host without printing it.
2. Stop/pause the old gateway.
3. Start/restart the target gateway.
4. Send a Telegram test.
5. Verify the target gateway can access the files that motivated the move.
6. Keep the other host as SSH worker, not active bot owner.

If token values must be copied, do it through the user's approved secret store or a direct secure command. Never paste token values into chat, manager docs, logs, or skills.

## Gbrain and Memory Discipline

- Brain-first lookup before researching known people, companies, projects, or concepts.
- Use the gbrain instance on the host that has the relevant corpus and permissions.
- Stable environment facts go into memory or manager references.
- Reusable workflows go into skills.
- Session/task progress goes into continuity logs or reports, not durable memory.
- When synchronizing memories between hosts, sync compact stable facts, not full transcripts.

## Context Discipline

- Keep the parent as orchestration and final synthesis.
- When one message contains several unrelated faults ("review the Notion layout, plus what posted this tweet, plus whether the reply automation lies"), fan out one subagent per question in a single `delegate_task` call with an output schema and a named evidence handle, then answer from their reports. Do NOT inline-grep across hosts to answer them yourself — Max has said this directly ("orchestrator thin and run agents, don't pollute your context"), and multi-host greps are exactly what burns the parent's window on output it cannot use.
- Give each child the exact artifact to start from (page/DB id, post id, job id, host hop) and the verification it must return, since children inherit none of the parent's context and cannot ask questions.
- Use `delegate_task` for fast bounded local subtasks.
- Use remote one-shot Hermes for host-local tasks.
- For long investigations/debugging/research from Telegram, prefer a background remote Hermes worker with one self-contained prompt and a report-file path. Do not hold the parent Telegram turn hostage with foreground tool-by-tool inspection when a worker can report back later.
- Use durable spawned/tmux/background Hermes for long work that must survive parent interruption.
- Use LCM/RAM recovery only when context is actually full or history is needed; do not make it the normal operating mode.
- Ask subagents for verifiable handles, not long prose dumps.

## Post-Success Closeout

After a successful task, update the durable layers when they actually gained value:

1. gbrain/wiki — write stable knowledge, entity facts, project architecture, source-backed research, decisions, and reusable context. Do not dump raw task chatter.
2. Manager — update host-local runbooks, commands, paths, service ownership, pitfalls, deployment notes, and next-time shortcuts.
3. Skills — create or patch skills when the task produced a reusable workflow, solved a tricky failure, or corrected an old procedure.
4. Memory — promote only compact stable facts or user preferences that should affect future sessions.
5. Continuity logs — record important attempts/outcomes for review, especially multi-step or autonomous work.

Skip updates when the task was trivial or nothing durable changed. The rule is not "write everywhere"; it is "leave the durable systems better than the chat transcript."

## Shared Skills Across Hosts

Current fleet skill sync is managed from the main Mac by:

```bash
~/.hermes/scripts/hermes_skill_fleet_sync.sh
```

It is installed as the LaunchAgent `com.hermes.skill-fleet-sync` with `StartInterval=1800` seconds and `WatchPaths` on `~/.hermes/skills`, so newly created or edited skills are propagated quickly instead of waiting only for the 30-minute tick. The script:

1. Pulls remote-only runtime skills from `maxiclaw`, `uniclaw`, and `contabo` into local `~/.hermes/skills` without overwriting local versions.
2. Pushes the runtime union back to all remotes without `--delete`.
3. Excludes `.archive/` from sync/prompt indexing so old curation snapshots do not bloat prompts or create stale duplicate skill names.
4. Uses `rsync -L` on push so symlinked skills become real files on remotes.
5. Clears and rebuilds Hermes' `.skills_prompt_snapshot.json` via `agent.prompt_builder.build_skills_system_prompt()` on each host, so new sessions load the skill index quickly.
6. Runs `~/.hermes/scripts/hermes_skill_doctor.py` locally and remotely, writing `~/.hermes/logs/hermes-skill-doctor-last.json` for validation/duplicate/oversize audits.
7. Logs to `~/.hermes/logs/hermes-skill-fleet-sync.log` and backs up skills before sync.

Field-tested caveats:
- macOS `/bin/date` does not support `date -Is`; use `date '+%Y-%m-%dT%H:%M:%S%z'` in portable fleet scripts.
- Broken skill symlinks can make prompt snapshot builds noisy/slow (`Failed to parse skill file ... no such file`). Materialize them into real files before relying on fleet sync. The gstack skill symlinks were fixed by pulling real files from `mini:~/Desktop/Projects/gstack/.hermes/skills/` and then pushing with `rsync -L`.
- Verify with both count and load speed, e.g. `find ~/.hermes/skills -name SKILL.md | wc -l` and a Python timing of `build_skills_system_prompt()`.
- Host aliases drift. During the 2026-05-04 X-bookmark experiment lane, `mini` failed DNS resolution from the MacBook while `maxiclaw` worked; a fleet skill-sync script still using `HOSTS=(mini uniclaw contabo)` caused noisy failed syncs. Patch scripts/runbooks to `maxiclaw` after a live SSH probe and copy the patched script to workers that also run it.
- Agent-memory-trisync (`c963b69c522f`, script `sync_agent_memories.sh`) is a no-agent local cron. A mini/maxiclaw SSH timeout is worker reachability degradation, not memory data corruption. Use `BatchMode=yes` and a short `ConnectTimeout`, continue local Hermes ↔ Codex compatibility mirror steps, mark the unreachable host skipped/degraded, and escalate only after repeated failures or confirmed stale remote memory.
- `ConnectTimeout` only limits SSH connection setup; remote shell/prewarm commands can still hang after transport succeeds. Fleet LaunchAgent scripts that SSH into workers should also use `ServerAliveInterval`/`ServerAliveCountMax` and a hard per-command wrapper (for example Perl `alarm` around `ssh`) so one stuck host cannot leave a sync process running for hours.
- Tailscale auth drop on the MAIN Mac: if `ssh mini`/`maxiclaw` times out on tailnet IPs while the mini is reachable on the LAN, check the local client first (`tailscale status` → "Logged out"). Fix: `tailscale up` (prints auth URL; `--timeout=10m` bounds the wait). The mini's own tailscale and VNC (5900) are usually fine. LAN fallback while re-authing: `ssh maxsmacmini@maxiclaw.local` and `open vnc://maxiclaw.local` — the `mini-lan` alias (HostName maxiclaw.local) was added to main Mac ~/.ssh/config for this. Verify with `ping 100.121.158.120` + `nc -vz 100.121.158.120 5900` after auth.

## Verification Checklist

- [ ] Main Hermes can run `hermes chat -q 'Reply OK' -Q`.
- [ ] Main config has intended `delegation.max_spawn_depth`, `orchestrator_enabled`, and `max_concurrent_children`.
- [ ] `ssh mini 'zsh -lc "hermes --version"'` works.
- [ ] `~/.hermes/scripts/hermes_mini_worker.sh 'Reply with exactly MINI_OK'` works.
- [ ] Remote worker can read the intended repo/runbook.
- [ ] Skill sync LaunchAgent is loaded: `launchctl print gui/$(id -u)/com.hermes.skill-fleet-sync`.
- [ ] LaunchAgent has both `StartInterval=1800` and a `WatchPaths` trigger for `~/.hermes/skills`, so new/edited skills sync without waiting for the next interval.
- [ ] Skill count and prompt prewarm work on main, mini, uniclaw, and contabo.
- [ ] `~/.hermes/logs/hermes-skill-doctor-last.json` exists locally and on each remote; remaining issues are only accepted oversize/reference-split candidates, not parse errors, broken symlinks, or duplicate active names.
- [ ] Gateway owner is singular if Telegram is involved.
- [ ] Post-success closeout considered: gbrain/wiki, manager, skills, memory, and continuity logs updated where useful.

- [ ] For Matrix fleet rooms, every expected bot account is a joined room member.
- [ ] For Matrix fleet action readiness, each claimed-working bot has a visible proof-marker reply after being asked to use a tool; channel health or membership alone is not enough.
- [ ] For OpenClaw Matrix, `openclaw plugins install @openclaw/matrix` has been run, `channels.matrix` is configured with strict room allowlists/mentions, `openclaw channels status` is healthy, and plugin logs do not show `skipping room message` / `no-mention` for the proof test.

## Common Pitfalls

0. **Inventory every candidate host before installing or downloading anything.** Max's rule: if a tool may already exist on one of his machines, look first and copy it to the host that needs it — do not assume the machine you are SSH'd into is the only candidate, and do not re-download a large installer that is already sitting on another host. One probe loop across the candidates (`for b in <tools>; do command -v $b; done` with PATH exported) plus `stat -f%Su /dev/console` answers both "is it installed" and "who owns the desktop here" before any download starts. Cross-host app/binary copy recipe: `macos-computer-use/references/remote-mac-control.md`.

1. Treating `delegate_task` as durable. It is synchronous and dies with the parent turn. Use spawned Hermes/tmux/cron for durable work.
2. Running the same Telegram bot token on two gateways. Pick one active owner.
3. Forgetting mini's PATH issue. Use `zsh -lc`.
4. Passing vague prompts to remote workers. Subagents do not inherit parent context.
5. Copying secrets to fix a permission issue. Ask Max and prefer least privilege.
6. Writing task logs into memory. Memory is for compact durable facts; logs belong in manager/state/reports.
7. Using deeper subagents as a vibe. Depth is for clean decomposition with verification, not for hiding confusion.
8. For Contabo→mini model calls, assuming a public/Cloudflare URL is fine for long image analysis. Prefer a private/direct route and verify from inside the production container; host-level curl success is not enough.
10. Saying a Matrix bot “works” because it joined the room. Joined means reachable identity only. Prove action with a unique marker reply after a tool-using request, and separate membership/channel/runtime/model-auth/mention-policy failures in the report.
11. For OpenClaw Matrix room triggers, assuming `m.mentions.user_ids` alone will satisfy mention detection. Use a visible mention/text pattern, keep strict allowlists, and check plugin logs for `skipping room message` / `no-mention` before chasing unrelated runtime problems.
12. Treating "I am on the MacBook" as "I am the control plane". The MacBook is the workstation (interactive client); MAIN is the M4 mini. The names collide in prose and the rule was historically reversed; `catalog/hosts.yml` is the only place to settle it.
13. Routing work by host name ("if task == X → ssh uniclaw"). Route by capability instead — see "Capability-based host routing". Offline ≠ unavailable: uniclaw is offline on the tailnet as of 2026-10-04 but is still classified as a Max-owned active agent worker, and work should land here when it is reachable again.
14. Treating `python3 -m http.server` as tailnet-safe by default. It binds 0.0.0.0 and serves its whole working directory — start in `~/Desktop` and you hand the entire Desktop to the LAN. Bind the tailnet interface explicitly and serve from a dedicated directory. Full bind/verify recipe in `mini-always-on-service-hosting` ("Serving a statically generated view").
15. Editing the canonical host inventory (`manager/catalog/hosts.yml`) from a session whose earlier write was a `write_file` to the same path triggers the stale-write guard even when the conversation feels like a single sweep. The guard requires a fresh `read_file` of the entire file before a `write_file` will overwrite it; without that, the edit fails with `Refusing to overwrite ... never read, only patched`. Patches against the same file work fine; full rewrites need either the full re-read or a sequence of `patch` calls instead.
16. The protected `AGENTS.md` write guard (both `~/Desktop/AGENTS.md` and `manager/AGENTS.md`) refuses edits and explicitly notes "Silence is not consent" — do NOT retry the same edit via another path (`terminal`, `execute_code`, or another `patch`). Land the intended policy as a real repo doc the user can review (`docs/fleet-routing-and-privacy.md`), then hand back paste-ready text so the user applies the protected-file change themselves.
