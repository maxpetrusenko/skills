# Hermes Assist remote setup research — 2026-05-29

Session context: Max asked how Hermes/an agent could be moved or unpacked onto someone else's machine, see that machine, use local authentication with consent, set them up with their own agent, and then remove itself. He also asked for an iPhone-readable temporary URL with source URLs.

## Distilled decision

Build a consent-based **Hermes Assist** helper, not a stealth/persistent agent.

Best shape:

- signed helper app/installer;
- local consent UI;
- one-time pairing code or QR;
- helper/operator identity displayed;
- explicit capability scopes;
- outbound-only tunnel/control channel;
- isolated Hermes temporary profile on target machine;
- visible stop button;
- short-lived tokens and revocation;
- audit timeline;
- clean uninstall/removal.

## Strong recommendation

Do not build remoting primitives first. Reuse existing products/protocols:

- attended GUI support: TeamViewer QuickSupport, Splashtop SOS, Microsoft Quick Assist, Chrome Remote Desktop, RustDesk;
- tunnels/access: Cloudflare Tunnel/Access, Tailscale SSH/Serve/Funnel, Teleport;
- endpoint management: FleetDM, Apple/Windows MDM, Intune Remote Help;
- agent/runtime: Hermes Agent, Codex CLI, Claude Code, Claude/OpenAI Computer Use, Playwright MCP, browser-use, OpenHands Runtime.

Build the consent/orchestration layer: pairing, permissions, approvals, session expiry, audit aggregation, policy, and cleanup.

## MVP plan

1. Small Go/Rust/Tauri helper app.
2. macOS beta: signed/notarized `.app` in `.dmg`; use `.pkg` only if installing LaunchAgent/daemon.
3. Windows beta: signed portable `.exe` or NSIS/Inno installer; WinGet later after silent install/uninstall exists.
4. Helper installs Hermes via official installer or pinned release.
5. Helper creates isolated profile: `~/.hermes/profiles/setup-helper`.
6. Helper starts local UI on `127.0.0.1:<random-port>` with random token.
7. Optional Cloudflare Quick Tunnel/Tailscale Serve for temporary remote review/control.
8. Production uses named Cloudflare Tunnel + Access or Tailscale/Teleport policy, not unauthenticated public URLs.
9. Every risky command/action is previewed and requires approval.
10. Cleanup removes helper, tunnel credentials, temp profile, launch agent/service if any, and temp logs unless user elects to keep logs.

## Security non-negotiables

- Explicit user initiation every session.
- View-only/default diagnostics before control.
- Separate approval for terminal, file writes, install software, or elevation.
- Short-lived tokens/certs; no long-lived customer-machine credentials.
- Outbound-only connection; no inbound listener exposed to internet.
- Visible local session indicator and stop button.
- Backend kill switch and tunnel/token revocation.
- Signed binaries; notarized macOS distribution for public use; Authenticode signing on Windows.
- Audit logs exclude passwords, tokens, keystrokes, screenshots, and file contents by default.
- No bypassing Gatekeeper/TCC/UAC/SmartScreen/EDR/AV.
- No stealth persistence, hidden auto-start, credential collection, or unattended access on personal/friend machines by default.

## Source URLs checked

Hermes / local agents:

- Hermes Agent: https://github.com/NousResearch/hermes-agent
- Hermes quickstart: https://hermes-agent.nousresearch.com/docs/getting-started/quickstart
- Codex CLI: https://developers.openai.com/codex/cli
- Claude Code setup: https://code.claude.com/docs/en/setup
- OpenHands local setup: https://docs.openhands.dev/openhands/usage/run-openhands/local-setup
- OpenHands Runtime: https://runtime.all-hands.dev/

Computer/browser use:

- Claude Computer Use: https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool
- Anthropic computer-use demo: https://github.com/anthropics/anthropic-quickstarts/tree/main/computer-use-demo
- OpenAI Computer Use: https://developers.openai.com/api/docs/guides/tools-computer-use
- Browserbase + OpenAI CUA: https://docs.browserbase.com/integrations/openai-cua/introduction
- Playwright MCP: https://playwright.dev/mcp/introduction
- browser-use: https://github.com/browser-use/browser-use

Remote support:

- TeamViewer QuickSupport: https://www.teamviewer.com/en-us/global/support/knowledge-base/teamviewer-classic/modules/quicksupport/
- Splashtop SOS: https://sos.splashtop.com/
- Microsoft Quick Assist: https://learn.microsoft.com/en-us/windows/client-management/client-tools/quick-assist
- Chrome Remote Desktop: https://remotedesktop.google.com/
- RustDesk self-host: https://rustdesk.com/docs/en/self-host/
- Zoho Assist: https://www.zoho.com/assist/

Tunnels/access:

- Cloudflare Tunnel: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/
- Cloudflare Quick Tunnels: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/
- Cloudflare browser RDP: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/use-cases/rdp/rdp-browser/
- Tailscale SSH: https://tailscale.com/docs/features/tailscale-ssh
- Tailscale ephemeral nodes: https://tailscale.com/docs/features/ephemeral-nodes
- Teleport session recording: https://goteleport.com/docs/reference/architecture/session-recording/

Packaging:

- Apple packaging Mac software: https://developer.apple.com/documentation/xcode/packaging-mac-software-for-distribution
- Apple notarization: https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution
- Apple hardened runtime: https://developer.apple.com/documentation/security/hardened-runtime
- Windows code signing: https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options
- MSIX: https://learn.microsoft.com/en-us/windows/msix/
- WinGet: https://learn.microsoft.com/en-us/windows/package-manager/winget/
- Tauri DMG: https://v2.tauri.app/distribute/dmg/

Security standards:

- OAuth Device Authorization Grant, RFC 8628: https://datatracker.ietf.org/doc/html/rfc8628
- OAuth Security BCP, RFC 9700: https://www.rfc-editor.org/rfc/rfc9700.html
- NIST Zero Trust Architecture: https://csrc.nist.gov/pubs/sp/800/207/final
- OWASP Logging Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP Session Management: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- Windows UAC: https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/
- Apple Privacy & Security settings: https://support.apple.com/guide/mac-help/change-privacy-security-settings-on-mac-mchl211c911f/mac

## Temporary URL/report pattern used

For Max's iPhone review request, generated a static mobile HTML report, served it locally, exposed via localhost.run, verified the exact public URL returned `200` and contained content-specific needles, wrote `state.json` under `~/.hermes/tmp-hosts/remote-agent-report`, and scheduled cleanup.

This belongs partly to `temporary-subdomain-hosting`; the durable domain knowledge belongs in `remote-setup-agent`.
