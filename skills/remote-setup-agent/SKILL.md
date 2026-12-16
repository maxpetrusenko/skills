---
name: remote-setup-agent
description: Design or operate a consent-based temporary agent/helper that runs on another person's machine for setup, diagnostics, local-auth workflows, or remote assistance, then cleanly removes itself. Use for Hermes Assist-style installers, remote setup sessions, customer/friend machine onboarding, scoped tunnels, and packaging/security decisions.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [remote-support, consent, setup-agent, packaging, tunnels, computer-use, hermes, security]
    related_skills: [hermes-agent, agent-service-identity-setup, temporary-subdomain-hosting, multi-lane-research-orchestration]
---

# Remote Setup Agent

## Trigger

Use this skill when Max asks how to:

- run Hermes or another agent on someone else's machine;
- make a double-click helper/installer that can see or operate that machine;
- use the target machine's local auth/browser/session while the owner is present;
- set up a friend/customer/client with their own agent;
- provide temporary remote setup help and then remove the helper;
- package a consent-based local helper for macOS/Windows/Linux;
- compare build-vs-buy remote support, tunnels, endpoint-management, or computer-use options.

This is not a stealth/persistence workflow. Treat it as legitimate attended remote support plus scoped local automation.

## Core stance

Build **Hermes Assist**, not a malware-shaped agent.

The product should be a signed, visible, consent-first setup helper:

1. User intentionally downloads/runs it from a trusted URL.
2. Helper displays what it is and what access it wants.
3. User approves a short-lived session and exact capabilities.
4. Helper connects outbound to a control plane or tunnel.
5. Agent acts through scoped local tools.
6. Sensitive actions require local confirmation.
7. Session expires; tokens/tunnel/profile are revoked.
8. Helper and temporary state can be removed cleanly.

Never frame this as bypassing OS security, hiding on a machine, harvesting credentials, or persisting without consent.

## Default architecture

```text
trusted URL
  -> signed helper download
  -> local consent UI
  -> one-time pairing code / QR
  -> helper identity + requested capability shown to user
  -> short-lived outbound TLS/WebSocket/WebRTC tunnel
  -> scoped local tools: screen, browser, terminal, files, installer
  -> audit timeline + visible stop button
  -> cleanup/uninstall
```

Capabilities should be separate grants:

- view screen;
- control mouse/keyboard;
- browser automation;
- terminal commands;
- file read/write;
- install/update software;
- file transfer;
- elevation/admin actions;
- reboot/reconnect.

Default to view-only or diagnostics. Require a second consent for full control, terminal, file writes, or elevation.

## Fast path: use existing remote support first

For a demo or one-off support session, do not build remoting infrastructure.

Reuse one of:

- TeamViewer QuickSupport: one-time support executable.
- Splashtop SOS: user runs app and shares session ID.
- Microsoft Quick Assist: Windows built-in/support-code model.
- Chrome Remote Desktop: simple browser/Google remote support.
- RustDesk: open/self-hostable remote desktop stack.

Use Hermes/Codex/Claude as the operator assistant while a human retains oversight. This proves workflows before investing in packaging, signing, tunnels, and audit infrastructure.

## MVP: Hermes Setup Helper

Build a small helper app rather than repackaging all of Hermes immediately.

MVP shape:

- Go/Rust/Tauri helper; Python/PyInstaller is acceptable for internal beta but build per OS.
- macOS: signed/notarized `.app` or `.dmg`; `.pkg` only if installing LaunchAgents/daemons.
- Windows: signed portable `.exe`, NSIS/Inno/WiX installer; WinGet later after silent install/uninstall exists.
- Linux/power users: shell installer or Docker Compose, but Docker is not good for host setup tasks.
- Installs or updates Hermes via official installer/pinned release.
- Creates isolated temporary profile, e.g. `~/.hermes/profiles/setup-helper`.
- Starts local UI on `127.0.0.1:<random-port>` with a random token.
- Optional quick tunnel for temporary review/control; production should use named tunnel + Access/SSO.
- Shows a command transcript and requires approval for risky actions.
- Includes `End session`, `End and remove helper`, and separate `Remove Hermes too` options.

Hermes install baseline:

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
hermes profile create setup-helper
hermes setup
```

Hide this behind UI for nontechnical users, but keep the transcript visible.

## Build-vs-buy guidance

Do not build these from scratch unless there is a strong reason:

- GUI remoting / remote desktop;
- NAT traversal / relay infrastructure;
- SSH gateway / privileged access management;
- endpoint inventory / package deployment;
- session recording backend;
- arbitrary-code sandbox runtime;
- OS-specific packaging/security primitives.

Reuse:

- **Remote GUI:** RustDesk self-hosted, TeamViewer, AnyDesk, Splashtop, Chrome Remote Desktop.
- **Tunnels/access:** Cloudflare Tunnel + Access, Tailscale Serve/SSH/Funnel, Teleport.
- **Endpoint management:** FleetDM, MDM, Intune Remote Help.
- **Agent runtime:** Hermes Agent, OpenHands Runtime, devcontainers/Codespaces pattern, Claude/OpenAI Computer Use, Playwright MCP/browser-use for browser-only flows.
- **Packaging:** Apple Developer ID + notarization, Windows Authenticode + NSIS/Inno/WiX/MSIX depending on scope.

Build only the consent/orchestration layer: pairing, scopes, approvals, audit aggregation, expiry, revocation, UX, and cleanup.

## Security requirements

Must have:

- explicit user initiation every session;
- helper identity and requested scope shown locally;
- short-lived session tokens/certs;
- no long-lived customer-machine credentials;
- outbound-only connection; no raw public shell;
- visible session indicator and local stop button;
- backend kill switch and token/tunnel revocation;
- signed binaries and notarized macOS distribution for public use;
- Authenticode-signed Windows binary/installer;
- minimal audit logs without passwords, tokens, keystrokes, screenshots, or file contents by default;
- clean uninstall and profile/tunnel cleanup.

Red lines:

- no stealth persistence;
- no hidden auto-start;
- no bypassing Gatekeeper, TCC, UAC, SmartScreen, EDR, or antivirus;
- no collecting/storing user passwords or admin credentials;
- no unattended access on personal/friend machines by default;
- no broad full-home/full-disk access unless explicitly selected and necessary;
- no silent file transfer or session recording.

## macOS constraints

Public macOS distribution needs:

- Developer ID signing;
- hardened runtime;
- notarization with `notarytool`;
- stapling;
- clean test on a fresh Mac.

Expect explicit TCC prompts for screen recording, accessibility/input control, automation, microphone/camera, and full disk access. Guide the user through System Settings; do not try to silently grant these permissions. For managed Macs, PPPC profiles require user-approved MDM.

## Windows constraints

Public Windows distribution needs:

- Authenticode signing and timestamping;
- SmartScreen reputation planning;
- per-user install by default;
- UAC prompts preserved and visible;
- optional service only when the user intentionally enables persistence;
- uninstall that removes services, scheduled tasks, tunnel credentials, app state, and temp logs.

MSIX is useful for GUI lifecycle/isolation but can be restrictive for broad host setup. NSIS/Inno/WiX are often more practical for early agent helpers.

## Remote URL/reporting pattern

When Max asks for an iPhone-readable temporary URL for research/spec review:

1. Produce a compact mobile HTML report with the decision, architecture, sources, and next steps.
2. Host a local static server bound to `127.0.0.1`.
3. Expose it through a quick tunnel only when content is safe to be public-ish.
4. Verify the exact public path returns `200`, contains report-specific needles, and is not a tunnel interstitial.
5. Save state under `~/.hermes/tmp-hosts/<name>/state.json` with PIDs/session IDs and URL.
6. Schedule cleanup for 24-48h later.

For detailed session capture, see `references/hermes-assist-research-2026-05-29.md`.

## Verification checklist

Before telling Max a remote setup approach is viable:

- [ ] Consent and scope prompts are explicit.
- [ ] User can stop locally without asking the operator.
- [ ] Tokens/tunnels are short-lived and revocable.
- [ ] No inbound public port or raw shell is exposed.
- [ ] macOS/Windows security prompts are respected.
- [ ] Installer/helper is signed or the beta risk is called out plainly.
- [ ] Cleanup removes helper, temporary Hermes profile, tunnel creds, services/launch agents, and temp logs unless user keeps them.
- [ ] Audit logs capture consent/scope/action metadata without secrets.
- [ ] Any source URLs are current and from official docs or reputable projects.

## Common pitfalls

1. Saying “move Hermes to their machine” without separating brain/control plane, local helper, tunnel, and target user's own future agent identity.
2. Treating local auth as something the remote agent should steal. Correct model: the user is present and approves locally; credentials are not collected.
3. Starting with a custom remote desktop implementation. Reuse TeamViewer/RustDesk/Cloudflare/Tailscale/Teleport where possible.
4. Exposing a public shell or dashboard with only a lucky random URL. Use auth, capability gates, and short TTLs.
5. Installing a persistent background service for a one-time setup session. Default should be run-once.
6. Creating one narrow skill per support session. This is a class-level workflow; put session details under `references/`.
