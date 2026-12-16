# VPS control-station folder pattern

Source: X bookmark from @shannholmberg, 2026-05-12, `https://x.com/shannholmberg/status/2054309307492290988`.

Use this when Max wants a remote/VPS Hermes setup that can be managed quickly from laptop/phone and can spawn isolated agents per project without rediscovering context.

## Pattern

Keep a single private control folder on the VPS, e.g. `vps-agents/`, that is documentation-first and safe to back up. The folder is a map of the operator surface, not a place for secret values.

```text
vps-agents/
├── README.md                 overview + how to use it
├── CLAUDE.md or HERMES.md    auto-loaded agent context for the control folder
├── agents/hermes-main/
│   ├── inventory.md          IP/hostname/role/owner/access path; no secrets
│   ├── docker.md             isolation + first-boot checklist
│   ├── runbook.md            common break/fix scenarios
│   ├── env-map.md            env var/file names and ownership; no values
│   └── backup.md             private backup + restore smoke tests
└── shared/
    ├── security.md           host-wide hardening checklist
    └── commands.md           Docker/Hermes/UFW/read-only command cheat sheet
```

Optional ergonomics from the source: an `ssh hermes` alias and a pinned terminal multiplexer/session for instant re-entry.

## Quality bar

- The control folder should let a fresh agent answer: what runs here, how to reach it, which commands are safe, how to recover, and where config/secrets live by name only.
- It must not contain raw API keys, private keys, passwords, payment/social tokens, or production-only mutation commands without approval gates.
- Every mutating runbook command should name the target host/service and have a read-only verification command next to it.
- Prefer Hermes profiles, git worktrees, separate Unix users, or containers for per-project isolation; choose the smallest boundary that actually prevents cross-project writes/secrets.

## Trial note

A sandbox skeleton was validated during the 2026-05-12 X bookmark learning run under `~/.hermes/state/agentic-tool-watch/runs/20260512-230640/vps-agents/`. Validation checked that required docs existed and no obvious secret markers were present.

## Relationship to remote manager docs

This complements `remote-manager-runbook-pattern.md`: remote manager docs are project/domain-specific runbooks; this pattern is the top-level VPS control-station layout that makes those runbooks discoverable and portable.
