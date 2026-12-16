# Safe gateway/network maintenance coordinator pattern

Session learning from 2026-04-30 Mission Control / maintctl work.

Use this when Max asks for gateway, network, VPN, daemon, scheduler, or other maintenance that could interrupt active agents. Do not run restart/kill/network commands directly when active work may exist. Route through a coordinator or first build one.

Core pattern:
1. Detect active agents before risky maintenance:
   - process scan for Hermes/OpenClaw/Claude/Codex/opencode/agent keywords
   - tmux sessions/panes
   - launchd/systemd jobs
   - crontab scheduled agent work
   - explicit heartbeat leases from agents
2. Classify risk using both the declared action and the actual command. A benign label must not bypass the gate if the command contains `gateway`, `restart`, `launchctl`, `tailscale`, `network`, `dns`, `kill`, etc.
3. If active agents exist, queue normal maintenance instead of executing it.
4. For urgent maintenance:
   - create a request in `notifying` state
   - notify/checkpoint active agents where possible
   - set a grace deadline
   - require a generated confirmation token after grace expires
   - never accept a request id as a confirmation token
5. Save state before executing any non-dry-run command, especially after marking a request `running`, so a crash/reboot does not make an already-started command look unstarted.
6. Redact confirmation tokens from public status JSON or dashboard evidence.
7. Expose read-only coordinator status in dashboards; dashboards should not call restart/run/drain commands.
8. Verify with dry-runs and temp state before touching real services.

Concrete Max-machine implementation from this session:
- Coordinator CLI: `/Users/maxpetrusenko/.local/bin/maintctl`
- Source/tests/docs:
  - `/Users/maxpetrusenko/.hermes/maintenance/maintctl.py`
  - `/Users/maxpetrusenko/.hermes/maintenance/test_maintctl.py`
  - `/Users/maxpetrusenko/.hermes/maintenance/README.md`
- State/logs: `~/.hermes/maintenance/`
- Mission Control integration: `/Users/maxpetrusenko/Desktop/Projects/mission-control/scripts/collect-status`

Regression tests worth keeping:
- risky command blocks even with benign action label
- normal blocked run queues instead of executing
- urgent request requires confirm token and obeys grace period
- request id cannot bypass urgent confirmation
- public `status --json` redacts confirm tokens
- dry-run execution records an attempt without executing command

Safe verification snippets:
```bash
cd ~/.hermes/maintenance
python3 -m py_compile maintctl.py test_maintctl.py
python3 test_maintctl.py

tmp=$(mktemp -d)
export HERMES_MAINTENANCE_HOME="$tmp" HERMES_MAINTCTL_FAKE_ACTIVE=1 HERMES_MAINTCTL_TEST_EMPTY=1
~/.local/bin/maintctl run safe-label --dry-run -- /usr/bin/true gateway restart; echo $?
~/.local/bin/maintctl run network-restart --dry-run -- /usr/bin/true; echo $?
~/.local/bin/maintctl status --json | grep '<redacted>' || true
rm -rf "$tmp"
unset HERMES_MAINTENANCE_HOME HERMES_MAINTCTL_FAKE_ACTIVE HERMES_MAINTCTL_TEST_EMPTY
```

Pitfalls:
- `status --json` can still return exit code 10 when blocked. Callers must parse stdout even on non-zero exit and treat the non-zero as a status verdict, not necessarily a command failure.
- Broad process matching will create false positives. That is acceptable for safety, but it can push users toward urgent flows; keep urgent flows token+grace guarded.
- Heartbeat leases are better than process-name guesses for real agents; prefer adding heartbeats for long-running agents over weakening detection.
- Environment variables like `MISSION_CONTROL_ROOT` or `HERMES_MAINTENANCE_HOME` can leak from tests into real dashboard refreshes. Unset them before final real verification.
- Do not claim gateway state from notes. Verify with process/launchctl/hermes status in the same run, and show before/after if proving no restart happened.
